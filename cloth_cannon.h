#pragma once
#include <vector>

extern int WIDTH, HEIGHT;
extern int REST;
extern int CLOTH_SIZE_LENGTH;
extern int CLOTH_SIZE_WIDTH;
extern int GRID_LEFT;
extern int GRID_TOP;

std::vector<std::vector<int>> build_cloth();
