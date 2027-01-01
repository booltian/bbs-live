package bbslive.mixin;

import bbslive.Live;
import net.minecraft.class_1041;
import org.lwjgl.glfw.GLFW;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** A hidden start: the window is invisible from the moment it is made, so it never gets the focus, and without that it can't take the mouse. */
@Mixin(value = class_1041.class, remap = false)
abstract class WindowMixin {
	@ModifyArg(method = "<init>", at = @At(value = "INVOKE", target = "Lorg/lwjgl/glfw/GLFW;glfwCreateWindow(IILjava/lang/CharSequence;JJ)J"), index = 0)
	private int bbslive$hide(int width) {
		if (Live.hidden) GLFW.glfwWindowHint(GLFW.GLFW_VISIBLE, GLFW.GLFW_FALSE);
		return width;
	}
}
