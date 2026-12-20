#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <windows.h>

int main() {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);


    std::ifstream input("tasks.txt");
    if (!input.is_open()) {
        std::cerr << "Ошибка: не удалось открыть tasks.txt\n";
        return 1;
    }

    std::ofstream output("answers.txt");
    if (!output.is_open()) {
        std::cerr << "Ошибка: не удалось создать answers.txt\n";
        return 1;
    }

    std::string line;
    int line_number = 0;
    int processed = 0;
    bool had_errors = false;

    while (std::getline(input, line)) {
        ++line_number;
        if (line.empty()) {
            continue;
        }

        std::istringstream row(line);
        int task_id;
        long long a;
        long long b;
        std::string operation;
        std::string extra;

        if (!(row >> task_id >> operation >> a >> b) || (row >> extra)) {
            std::cerr << "Ошибка формата в строке " << line_number
                      << ". Ожидается: ID OPERATION A B\n";
            had_errors = true;
            continue;
        }

        long long result;
        if (operation == "ADD") {
            result = a + b;
        } else if (operation == "SUB") {
            result = a - b;
        } else if (operation == "MUL") {
            result = a * b;
        } else {
            std::cerr << "Неизвестная операция '" << operation
                      << "' в строке " << line_number << "\n";
            had_errors = true;
            continue;
        }

        output << task_id << ' ' << result << '\n';
        std::cout << "Задание #" << task_id << " обработано: " << result << '\n';
        ++processed;
    }

    output.close();
    std::cout << "Готово. Обработано заданий: " << processed << '\n';

    return had_errors ? 1 : 0;
}
