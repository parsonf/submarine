#version 330

in vec2 fragCoord;
out vec4 fragColor;

uniform float time;
uniform vec2 resolution;
uniform sampler2D mainTexture;

// Water shader with reflections and caustics
void main() {
    vec2 uv = fragCoord / resolution;
    
    // Sample the main scene
    vec4 scene = texture(mainTexture, uv);
    
    // Water area detection (lower half of screen)
    float waterStart = 0.5;
    if (uv.y > waterStart) {
        // Water waves
        float wave1 = sin(uv.x * 10.0 + time * 2.0) * 0.005;
        float wave2 = sin(uv.x * 15.0 - time * 1.5) * 0.003;
        float wave3 = sin(uv.y * 8.0 + time * 1.0) * 0.004;
        vec2 distortion = vec2(wave1 + wave2, wave3);
        
        // Distorted UV for water effect
        vec2 waterUV = uv + distortion;
        vec4 waterColor = texture(mainTexture, waterUV);
        
        // Caustics pattern
        float caustic1 = sin(uv.x * 30.0 + time * 3.0) * sin(uv.y * 25.0 + time * 2.5);
        float caustic2 = sin(uv.x * 20.0 - time * 2.0) * sin(uv.y * 30.0 - time * 3.5);
        float caustics = (caustic1 + caustic2) * 0.5 + 0.5;
        caustics = pow(caustics, 3.0) * 0.3;
        
        // Add caustics to water
        waterColor.rgb += vec3(caustics * 0.5, caustics * 0.6, caustics * 0.7);
        
        // Depth-based darkening
        float depth = (uv.y - waterStart) / (1.0 - waterStart);
        waterColor.rgb *= (1.0 - depth * 0.3);
        
        // Add blue tint to water
        waterColor.rgb = mix(waterColor.rgb, vec3(0.0, 0.3, 0.5), 0.3);
        
        fragColor = waterColor;
    } else {
        fragColor = scene;
    }
}
