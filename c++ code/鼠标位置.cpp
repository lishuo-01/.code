#include <windows.h>
#include <iostream>

// 获取并打印当前鼠标坐标
void printMousePos() {
    POINT pos; // 存储坐标的结构体（x 为横坐标，y 为纵坐标）
    GetCursorPos(&pos); // 获取当前鼠标位置，结果存入 pos
    std::cout << "当前鼠标坐标：(" << pos.x << ", " << pos.y << ")" << std::endl;
}

int main() {
    std::cout << "1秒后开始打印鼠标坐标（按 Ctrl+C 退出）..." << std::endl;
    Sleep(1000);

    // 循环打印坐标（每1000毫秒一次）
    while (true) {
        printMousePos();
        Sleep(1000); // 延迟500毫秒，避免输出太快
    }

    return 0;
}