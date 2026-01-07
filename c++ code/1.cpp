#include <iostream>
#include <windows.h> // system("pause") 需要这个头文件

int main() {
    // 解决外部窗口中文乱码
    system("chcp 65001"); 

    std::cout << "1秒后开始打印坐标（按回车键结束程序）..." << std::endl;
    
    // ... 这里写你的逻辑 ...

    // --- 关键一步：让窗口停住 ---
    std::cout << "程序运行完毕，按任意键关闭窗口..." << std::endl;
    system("pause"); 

    return 0;
}