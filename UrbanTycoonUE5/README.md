# URBAN TYCOON ULTRA — Unreal Engine 5

This is a separate native Unreal Engine project. The existing browser/Electron version is intentionally untouched.

## Initial foundation
- Native UE5 C++ project structure (targeting UE 5.5).
- Top-down/isometric city camera pawn.
- WASD movement, mouse-wheel zoom, Q/E rotation, hold right mouse and move mouse to orbit.
- Lumen and Nanite project defaults enabled; hardware ray tracing is not forced.

## Open on Windows
1. Install Unreal Engine 5.5 through Epic Games Launcher.
2. Install Visual Studio 2022 with **Game development with C++** and the Windows SDK.
3. Clone/download this repository and open `UrbanTycoonUE5/UrbanTycoonUE5.uproject`.
4. Allow Unreal to generate project files, then build when prompted.
5. In the editor, create a level and set it as the startup map. The C++ game mode is already configured.

## Planned implementation order
1. City terrain, roads and zoning grid.
2. Placeable buildings with preview/rotation/placement validation.
3. Economy, population, services and city statistics.
4. Traffic and pedestrians with scalable simulation.
5. Day/night, weather, lighting and polished purple/black management UI.

## Performance target
Designed to start at 1080p on a mid-range gaming PC. Use scalable quality settings; dense crowds and traffic should use distance-based simulation. A 16 GB RAM machine can open the project, but closing other heavy applications and later upgrading to 32 GB will help.

This is a foundation, not a finished game build. Content assets, level art and gameplay systems still need to be created and tested in Unreal Editor.