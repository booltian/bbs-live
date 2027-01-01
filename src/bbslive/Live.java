package bbslive;

import mchorse.bbs_mod.BBSMod;
import mchorse.bbs_mod.BBSModClient;
import mchorse.bbs_mod.BBSSettings;
import mchorse.bbs_mod.client.BBSRendering;
import mchorse.bbs_mod.data.DataToString;
import mchorse.bbs_mod.data.types.MapType;
import mchorse.bbs_mod.film.Film;
import mchorse.bbs_mod.film.Recorder;
import mchorse.bbs_mod.settings.values.base.BaseValueBasic;
import mchorse.bbs_mod.ui.dashboard.UIDashboard;
import mchorse.bbs_mod.ui.film.UIFilmPanel;
import mchorse.bbs_mod.ui.framework.UIScreen;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.irisshaders.iris.Iris;
import net.irisshaders.iris.api.v0.IrisApi;
import net.minecraft.class_1011;
import net.minecraft.class_304;
import net.minecraft.class_310;
import net.minecraft.class_315;
import net.minecraft.class_318;
import net.minecraft.class_3419;
import org.lwjgl.glfw.GLFW;
import org.lwjgl.openal.AL;
import org.lwjgl.openal.AL10;

import java.io.File;
import java.io.InputStream;
import java.io.RandomAccessFile;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.stream.Stream;

/**
 * Runs job files from <folder in dir.txt>/inbox (*.job, one step per line) inside the game, so BBS films can be
 * loaded, recorded and exported without the mouse or the window. With no job waiting, the mod does nothing.
 * Minecraft names are intermediary (class_310 = the client): it compiles against the jar Fabric already made.
 */
public final class Live implements ClientModInitializer {
	private static final Path DIR = dir();
	public static boolean hidden = startedHidden();   // WindowMixin asks before there is a window
	private static RandomAccessFile running;

	private Path inbox, out;
	private boolean ready;
	private String job;
	private final Deque<String> steps = new ArrayDeque<>();
	private final StringBuilder log = new StringBuilder();
	private int wait, poll;
	private Boolean cancelled;   // BBS says true when an export was cancelled, false when it finished
	private boolean exporting;
	private long exportStart;
	private final Map<class_304, Integer> held = new HashMap<>();

	private static Path dir() {
		try (InputStream in = Live.class.getResourceAsStream("/dir.txt")) {
			return Path.of(new String(in.readAllBytes(), StandardCharsets.UTF_8).strip());
		} catch (Exception e) {
			throw new IllegalStateException("bbs-live has no folder", e);
		}
	}

	/** live.py start leaves this mark; an old one (a start that failed) must not hide a game the user opens. */
	private static boolean startedHidden() {
		File mark = DIR.resolve("hide").toFile();
		boolean fresh = System.currentTimeMillis() - mark.lastModified() < 180_000;
		mark.delete();
		return fresh;
	}

	@Override
	public void onInitializeClient() {
		try {
			inbox = Files.createDirectories(DIR.resolve("inbox"));
			out = Files.createDirectories(DIR.resolve("out"));
			running = new RandomAccessFile(DIR.resolve("running").toFile(), "rw");   // Windows lets nobody delete it while the game is open: that is how live.py knows
		} catch (Exception e) {
			System.err.println("bbs-live is off: " + e);
			return;
		}
		ClientTickEvents.END_CLIENT_TICK.register(this::tick);
	}

	private void tick(class_310 mc) {
		if (!ready) { ready = true; if (hidden) show(mc, false); }
		if (hidden) {
			mc.method_61964().method_61939();     // counts as input: no slow idle frame rate while hidden
			volume(0F);   // silent, without touching the saved volume; every tick, as the game sets it too
		}
		held.entrySet().removeIf(e -> {
			boolean down = e.getValue() > 0;
			e.getKey().method_23481(down);
			e.setValue(e.getValue() - 1);
			return !down;
		});
		try {
			if (job == null) { if (++poll % 5 == 0) next(); return; }
			if (exporting) {
				if (cancelled == null) return;
				exporting = false;
				if (cancelled) throw new IllegalStateException("BBS cancelled the export. Is FFmpeg installed and on your PATH? "
					+ "After installing it, close Prism Launcher and this terminal and open them again. The game's own log says more: logs/latest.log");
				say("video " + newestVideo());
			}
			if (wait > 0) { wait--; return; }
			if (steps.isEmpty()) { finish("done"); return; }
			String line = steps.poll();
			say("> " + line);
			step(mc, line);
			for (int i = 0; i < 40 && line.startsWith("cmd ") && !steps.isEmpty() && steps.peek().startsWith("cmd "); i++)
				step(mc, steps.poll());     // a set can take thousands of commands: run them in batches, and log only the first
		} catch (Exception e) {
			say("ERROR " + e);
			finish("failed");
		}
	}

	private void next() throws Exception {
		Path file;
		try (Stream<Path> s = Files.list(inbox)) {
			file = s.filter(p -> p.toString().endsWith(".job")).min(Comparator.naturalOrder()).orElse(null);
		}
		if (file == null) return;
		job = file.getFileName().toString().replace(".job", "");
		log.setLength(0);
		steps.clear();
		wait = 0;
		String text = Files.readString(file);
		Files.delete(file);
		text.lines().map(String::strip).filter(l -> !l.isEmpty() && !l.startsWith("#")).forEach(steps::add);
	}

	private void finish(String state) {
		steps.clear();
		try {
			Path tmp = out.resolve(job + ".tmp");
			Files.writeString(tmp, state + "\n" + log);
			Files.move(tmp, out.resolve(job + ".result"), StandardCopyOption.REPLACE_EXISTING);
		} catch (Exception e) {
			System.err.println("bbs-live: could not write the result: " + e);
		}
		job = null;
	}

	@SuppressWarnings("unchecked")
	private void step(class_310 mc, String line) throws Exception {
		String[] a = line.split(" ", 2);
		String rest = a.length > 1 ? a[1] : "";
		String[] w = rest.split(" ");
		if (mc.field_1724 == null && !Arrays.asList("wait", "world", "show", "hide", "window", "quit").contains(a[0]))
			throw new IllegalStateException("no world is open");
		switch (a[0]) {
			case "wait" -> wait = Integer.parseInt(w[0]);
			case "world" -> {   // wait (up to 2 minutes of ticks) until the world has loaded
				int left = w[0].isEmpty() ? 2400 : Integer.parseInt(w[0]);
				if (mc.field_1724 != null) return;
				if (left <= 0) throw new IllegalStateException("the world did not open");
				steps.push("world " + (left - 20));
				wait = 20;
			}
			case "cmd" -> { mc.field_1724.field_3944.method_45730(rest); wait = 2; }
			case "load" -> {    // load <film> <json file>: save it as a film, then open it
				String[] p = rest.split(" ", 2);
				MapType data = DataToString.mapFromString(Files.readString(Path.of(p[1])));
				if (data == null) throw new IllegalArgumentException("not valid film data: " + p[1]);
				if (!BBSMod.getFilms().save(p[0], data)) throw new IllegalStateException("BBS could not save " + p[0]);
				open(mc).requestData(p[0]);
				wait = 20;
			}
			case "open" -> { open(mc).requestData(rest); wait = 20; }
			case "dump" -> {    // dump <film> <json file>
				String[] p = rest.split(" ", 2);
				Film film = (Film) BBSMod.getFilms().load(p[0]);
				if (film == null) throw new IllegalArgumentException("no film called " + p[0]);
				DataToString.write(new File(p[1]), film.toData(), true);
			}
			case "seek" -> { panel().setCursor(Integer.parseInt(w[0])); wait = 5; }
			case "shot" -> { UIFilmPanel.applyExportSizeToBBS(); steps.push("snap " + rest); wait = 4; }   // the film picture at export size
			case "snap" -> { BBSModClient.getScreenshotRecorder().takeScreenshot(new File(rest), BBSRendering.getTexture()); wait = 3; }
			case "window" -> {
				class_318.method_1663(mc.method_1522(), (class_1011 img) -> {
					try (img) { img.method_4314(Path.of(rest)); } catch (Exception e) { say("ERROR " + e); }
				});
				wait = 5;
			}
			case "set" -> {     // set <BBSSettings field> <value>, such as videoWidth 1920 or videoExportMinecraftSounds true; until the game closes; never saved to the user's settings
				Object field = BBSSettings.class.getField(w[0]).get(null);
				BaseValueBasic<Object> v = (BaseValueBasic<Object>) field;
				v.setRuntimeValue(switch (v.get()) {
					case Boolean b -> Boolean.valueOf(w[1]);
					case Integer i -> Integer.valueOf(w[1]);
					case Float f -> Float.valueOf(w[1]);
					default -> rest.split(" ", 2)[1];
				});
			}
			case "export" -> {
				UIFilmPanel p = panel();
				int ticks = ((Film) p.getData()).calculateDuration();
				if (ticks <= 0) throw new IllegalStateException("the film is empty");
				cancelled = null;
				exporting = true;
				exportStart = System.currentTimeMillis();
				p.recorder.setFinishedListener(c -> cancelled = c);
				UIFilmPanel.applyExportSizeToBBS();   // like BBS's own button: full size first, then record from the next frame
				BBSRendering.scheduleAfterNextExportFrame(() -> {
					p.recorder.startRecording(ticks, BBSRendering.getTexture().id, BBSRendering.getVideoWidth(), BBSRendering.getVideoHeight());
					if (!p.recorder.isExporting()) cancelled = true;
				});
			}
			case "record" -> {  // record <actor number>: the player acts it with key/look/tap, until "stop"
				Film film = (Film) panel().getData();
				mc.method_1507(null);
				BBSModClient.getFilms().startRecording(film, Integer.parseInt(w[0]), 0);
				if (BBSModClient.getFilms().getRecorder() == null) throw new IllegalStateException("recording did not start");
				steps.push("started 200");
			}
			case "started" -> { // skip BBS's countdown, so the next step is tick 0
				Recorder r = BBSModClient.getFilms().getRecorder();
				int left = Integer.parseInt(w[0]);
				if (r == null || left <= 0) throw new IllegalStateException("recording did not start");
				if (r.hasNotStarted()) steps.push("started " + (left - 1));
			}
			case "stop" -> {
				Recorder r = BBSModClient.getFilms().stopRecording();
				if (r == null) throw new IllegalStateException("nothing was recording");
				UIFilmPanel p = panel();
				p.applyRecordedKeyframes(r, (Film) p.getData());
				p.forceSave();
				open(mc);
				wait = 20;
			}
			case "key" -> held.put(key(mc.field_1690, w[0]), Integer.parseInt(w[1]));   // key <name> <ticks>, runs alongside
			case "tap" -> { class_304.method_1420(key(mc.field_1690, w[0]).method_1429()); wait = 1; }
			case "slot" -> mc.field_1724.method_31548().method_61496(Integer.parseInt(w[0]));
			case "look" -> { mc.field_1724.method_36456(Float.parseFloat(w[0])); mc.field_1724.method_36457(Float.parseFloat(w[1])); }
			case "turn" -> {    // turn <yaw> <pitch> <ticks>: a smooth look
				int n = Integer.parseInt(w[2]);
				float yaw = mc.field_1724.method_36454(), pitch = mc.field_1724.method_36455();
				float dy = (Float.parseFloat(w[0]) - yaw) / n, dp = (Float.parseFloat(w[1]) - pitch) / n;
				mc.field_1724.method_36456(yaw + dy);
				mc.field_1724.method_36457(pitch + dp);
				if (n > 1) steps.push("turn " + w[0] + " " + w[1] + " " + (n - 1));
			}
			case "panel" -> {   // panel <class name>: open another BBS screen, such as UIMorphingPanel
				open(mc);
				UIDashboard d = BBSModClient.getDashboard();
				d.setPanel(d.getPanels().panels.stream().filter(p -> p.getClass().getSimpleName().equals(rest)).findFirst()
					.orElseThrow(() -> new IllegalArgumentException("panels: " + d.getPanels().panels.stream().map(p -> p.getClass().getSimpleName()).toList())));
				wait = 20;
			}
			case "close" -> { mc.method_1507(null); wait = 5; }
			case "shaders" -> { IrisApi.getInstance().getConfig().setShadersEnabledAndApply(rest.equals("on")); wait = 20; }
			case "pack" -> { Iris.getIrisConfig().setShaderPackName(rest); Iris.reload(); wait = 20; }   // until the game closes
			case "show" -> show(mc, true);
			case "hide" -> show(mc, false);
			case "quit" -> { finish("done"); mc.field_1690.field_1837 = true; mc.field_1690.method_1640(); mc.method_1592(); }   // give the setting back without showing the window
			default -> throw new IllegalArgumentException("unknown step: " + a[0]);
		}
	}

	private static class_304 key(class_315 o, String name) {
		return switch (name) {
			case "forward" -> o.field_1894;
			case "back" -> o.field_1881;
			case "left" -> o.field_1913;
			case "right" -> o.field_1849;
			case "jump" -> o.field_1903;
			case "sneak" -> o.field_1832;
			case "sprint" -> o.field_1867;
			case "attack" -> o.field_1886;
			case "use" -> o.field_1904;
			default -> throw new IllegalArgumentException("unknown key: " + name);
		};
	}

	/** Hidden: no window and no sound, and Minecraft must not open its pause menu because the window has no focus. */
	private void show(class_310 mc, boolean visible) {
		hidden = !visible;
		mc.field_1690.field_1837 = visible;
		if (visible) volume(mc.field_1690.method_71978(class_3419.field_15250));
		long window = mc.method_22683().method_4490();
		mc.method_22683().method_4497(visible && (Boolean) mc.field_1690.method_42433().method_41753());   // vsync halves the speed of a hidden window
		if (visible) GLFW.glfwShowWindow(window); else GLFW.glfwHideWindow(window);
	}

	private static void volume(float gain) {
		try {
			AL.getCapabilities();   // throws until the game has started its sound; calling AL10 before that breaks it for good
		} catch (IllegalStateException e) {
			return;
		}
		AL10.alListenerf(AL10.AL_GAIN, gain);
	}

	private static UIFilmPanel panel() {
		UIFilmPanel p = BBSModClient.getDashboard().getPanel(UIFilmPanel.class);
		if (p.getData() == null) throw new IllegalStateException("no film is open");
		return p;
	}

	private static UIFilmPanel open(class_310 mc) {
		UIDashboard d = BBSModClient.getDashboard();
		if (UIScreen.getCurrentMenu() != d) UIScreen.open(d);
		UIFilmPanel p = d.getPanel(UIFilmPanel.class);
		if (d.getPanels().panel != p) d.setPanel(p);
		return p;
	}

	private String newestVideo() throws Exception {
		try (Stream<Path> s = Files.list(BBSRendering.getVideoFolder().toPath())) {
			return s.filter(p -> p.toString().endsWith(".mp4") && p.toFile().lastModified() >= exportStart)
				.max(Comparator.comparingLong(p -> p.toFile().lastModified()))
				.orElseThrow(() -> new IllegalStateException("no new video was written")).toString();
		}
	}

	private void say(String s) { log.append(s).append('\n'); }
}
