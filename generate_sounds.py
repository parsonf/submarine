"""
Simple sound generator for the Submarine game
This script generates basic sound effects using pygame's Sound module
"""

import pygame
import numpy as np
import array

pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

def generate_shoot_sound():
    """Generate a shooting sound effect"""
    sample_rate = 22050
    duration = 0.2  # seconds
    
    # Generate a quick rising tone
    samples = int(sample_rate * duration)
    wave = []
    
    for i in range(samples):
        t = i / sample_rate
        # Rising frequency from 200 to 600 Hz
        freq = 200 + (400 * (i / samples))
        # Exponential decay
        amplitude = 32767 * (1 - i / samples) ** 2
        value = int(amplitude * np.sin(2 * np.pi * freq * t))
        wave.append(value)
    
    sound = pygame.sndarray.make_sound(np.array(wave, dtype=np.int16))
    return sound

def generate_hit_sound():
    """Generate an explosion/hit sound effect"""
    sample_rate = 22050
    duration = 0.4  # seconds
    
    samples = int(sample_rate * duration)
    wave = []
    
    for i in range(samples):
        t = i / sample_rate
        # Mix of low rumble and noise
        freq = 100 - (80 * (i / samples))  # Descending tone
        amplitude = 32767 * (1 - i / samples) ** 1.5
        
        # Add noise component
        noise = np.random.uniform(-1, 1) * 0.3
        tone = np.sin(2 * np.pi * freq * t)
        
        value = int(amplitude * (tone * 0.7 + noise * 0.3))
        wave.append(value)
    
    sound = pygame.sndarray.make_sound(np.array(wave, dtype=np.int16))
    return sound

def generate_miss_sound():
    """Generate a miss/splash sound effect"""
    sample_rate = 22050
    duration = 0.3  # seconds
    
    samples = int(sample_rate * duration)
    wave = []
    
    for i in range(samples):
        t = i / sample_rate
        # Short noise burst with quick decay
        amplitude = 32767 * (1 - i / samples) ** 3
        
        # White noise for splash effect
        noise = np.random.uniform(-1, 1)
        value = int(amplitude * noise * 0.5)
        wave.append(value)
    
    sound = pygame.sndarray.make_sound(np.array(wave, dtype=np.int16))
    return sound

def save_sounds():
    """Generate and save all sound effects"""
    import wave
    print("Generating sound effects...")
    
    # Generate sounds
    shoot_sound = generate_shoot_sound()
    hit_sound = generate_hit_sound()
    miss_sound = generate_miss_sound()
    
    # Save using wave module
    def save_wav(sound_array, filename):
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(22050)
            wav_file.writeframes(sound_array.tobytes())
    
    shoot_array = pygame.sndarray.array(shoot_sound)
    save_wav(shoot_array, "sounds/shoot.wav")
    print("✓ shoot.wav created")
    
    hit_array = pygame.sndarray.array(hit_sound)
    save_wav(hit_array, "sounds/hit.wav")
    print("✓ hit.wav created")
    
    miss_array = pygame.sndarray.array(miss_sound)
    save_wav(miss_array, "sounds/miss.wav")
    print("✓ miss.wav created")
    
    print("\nAll sound effects generated successfully!")

if __name__ == "__main__":
    save_sounds()
    pygame.quit()
