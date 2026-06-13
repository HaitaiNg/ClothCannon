#include <iostream>
#include <vector>
#include <cmath>
#include <raylib.h>
#include "cloth_cannon.h"

using namespace std;

int WIDTH = 0, HEIGHT = 0;
int REST = 20;
int CLOTH_SIZE_LENGTH = 30;
int CLOTH_SIZE_WIDTH = 50;
int GRID_LEFT = 0;
int GRID_TOP = 100;


vector<vector<int>> build_cloth(){
    vector<vector<int>> cloth; 
    for(int y = 0; y < CLOTH_SIZE_LENGTH; y++){
        for(int x = 0; x < CLOTH_SIZE_WIDTH; x++){
            int px = (x * REST) + GRID_LEFT; 
            int py = (y * REST) + GRID_TOP; 
            cloth.push_back({px, py, px, py, y == 0}); //[x,y, old_x, old_y, pinned] 
        }
    }
    return cloth; 
}

vector<vector<int>> build_springs(int cloth_length){
    vector<vector<int>> springs;
    for(int i = 0; i < cloth_length; i++){
        if((i + 1) % 50 != 0)
            springs.push_back({i, i + 1, 1});
    }
    for(int i = 0; i < cloth_length - 50; i++){
        springs.push_back({i, i + 50, 1});
    }
    return springs;
}

int main(){
    InitWindow(0, 0, "ClothCannon"); 
    ToggleFullscreen(); 

    WIDTH = GetScreenWidth(); 
    HEIGHT = GetScreenHeight(); 

    auto cloth = build_cloth();
    auto springs = build_springs(cloth.size()); 
    return 0; 
}