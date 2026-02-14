#version 330

in vec2 fragCoord;
out vec4 fragColor;

uniform sampler2D mainTexture;
uniform vec2 resolution;
uniform float bloomIntensity;

// Bloom shader for glow effect
void main() {
    vec2 uv = fragCoord / resolution;
    vec4 color = texture(mainTexture, uv);
    
    // Extract bright areas
    float brightness = dot(color.rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 bloom = vec3(0.0);
    
    if (brightness > 0.7) {
        // Blur the bright areas
        float blurSize = 3.0 / resolution.x;
        for (int x = -4; x <= 4; x++) {
            for (int y = -4; y <= 4; y++) {
                vec2 offset = vec2(float(x), float(y)) * blurSize;
                vec4 sample = texture(mainTexture, uv + offset);
                float sampleBrightness = dot(sample.rgb, vec3(0.2126, 0.7152, 0.0722));
                if (sampleBrightness > 0.7) {
                    float weight = 1.0 / (1.0 + length(offset) * 10.0);
                    bloom += sample.rgb * weight;
                }
            }
        }
        bloom /= 20.0;
    }
    
    // Combine original with bloom
    fragColor = vec4(color.rgb + bloom * bloomIntensity, color.a);
}
