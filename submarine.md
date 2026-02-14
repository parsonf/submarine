# Project Purpose

This project is a recreation of the first program I ever wrote. This goes back to GW-BASIC days. This was written on a Tandy 1000, a very old computer before GUIs and mice.

# Project Overview

The program was a game called Submarine. Here is the game loop:
A ship sails from the left side of the screen to the right.
The only thing you can do is shoot missiles from your submarine (one shot for each ship that sails across). You either timed it right and the ship blew up, or you missed and the boat sailed away.
There would be 10 ships, and then a game score screen would be displayed. You could then quite the game or play again.

# Graphical Description

The game was colored simply by colored boxy squares, because this was before the days of proper GUIs.
There was a yellow sun, blue sky, a cloud or two, ocean line, and at the bottom of the screen, you could see two missile launching tubes, one from the bottom left angled towards the center and one from the bottom right angled towards the center, shooting at the boat in the distance. So what we are looking at is a perspective view.

# Title Screen

The Title screen should show the name of the game "Submarine". There should be two ways to play: "Classic Mode", which aims to stay true to the original as it was built, simulating the graphics from that era; and then "Modern Mode", which aims to spruce up the graphics to more like modern retrogaming graphics would look. But either way it plays effectively the same game.

# Keeping it Challenging

Each ship should travel at different speeds. 

# Packaging Requirements

This project should be configured to easily package this game up to an .exe, so that it can be shared easily with friends who use windows.

# Technical Specifications

## Technology Stack
- Python with Pygame for game engine and rendering
- PyInstaller for packaging to Windows .exe

## Controls
- **Spacebar**: Fire missile

## Missile Mechanics
- Missiles fire alternately from left and right tubes
- Missiles travel toward the center of the screen (perspective focal point where ships appear)
- Missiles should arc naturally toward the target point

## Hit Detection & Scoring
- Proximity-based scoring: The more exact the hit, the higher the points
- Collision detection with reasonable hitbox sizing

## Scoring System
- Score based on hit accuracy (closer hit = more points)
- Game score screen displays top 10 high scores
- Each high score entry includes a 10-character name
- High scores persist between game sessions

## Timing & Speed
- Ships travel at random speeds
- Each ship takes between 4-8 seconds to cross the screen
- 10 ships per game round

## Display
- Base resolution: 1024x768
- Window should be maximizable and support stretching
- Maintain aspect ratio when scaling

## Audio
- Simple shooting sound effect when firing missile
- Hit sound effect when missile hits ship
- Miss sound effect when missile misses ship
- No background music