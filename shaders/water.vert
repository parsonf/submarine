#version 330

in vec2 in_vert;
out vec2 fragCoord;

void main() {
    fragCoord = in_vert;
    gl_Position = vec4(in_vert * 2.0 - 1.0, 0.0, 1.0);
}
