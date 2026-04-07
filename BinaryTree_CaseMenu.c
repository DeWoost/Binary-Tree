#include <stdio.h>
#include <stdlib.h>
#include <conio.h>   // для _getch()
#include <windows.h> // для SetConsoleTextAttribute

typedef struct binaryTree {
    int index;
    int data;
    struct binaryTree *left;
    struct binaryTree *right;
    struct binaryTree *parent;
} binaryTree;

binaryTree* createNode(int index, int data) {
    binaryTree* newNode = (binaryTree*)malloc(sizeof(binaryTree));
    if (!newNode) {
        printf("Memory error!\n");
        exit(0);
    }
    newNode->index = index;
    newNode->data = data;
    newNode->left = NULL;
    newNode->right = NULL;
    newNode->parent = NULL;
    return newNode;
}

binaryTree* findInsertionPoint(binaryTree* root) {
    if (!root) return NULL;

    binaryTree* queue [100];
    int front = 0, back = 0;
    queue[back++] = root;
    while (front < back) {
        binaryTree* current = queue[front++];

        if (current->left == NULL) return current;
        if (current->right == NULL) return current;
        queue[back++] = current->left;
        queue[back++] = current->right;
    }
    return NULL;
}

binaryTree* findNodeByValue(binaryTree* root, int value, int isData) {
    if (!root) return NULL;
    binaryTree* queue[100];
    int front = 0, back = 0;
    queue[back++] = root;
    
    while (front < back) {
        binaryTree* curr = queue[front++];
        if (isData == '2') {
            if (curr->data == value) return curr;
        } else {
            if (curr->index == value) return curr;
        }
        if (curr->left) queue[back++] = curr->left;
        if (curr->right) queue[back++] = curr->right;
    }
    return NULL;
}

int countNodes (binaryTree* node) {
    if (!node) return 0;
    return 1 + countNodes(node->left) + countNodes(node->right);
}

void freeTree(binaryTree *node) {
    if (node != NULL) {
        freeTree(node->left);
        freeTree(node->right);
        free(node);
    }
}

void deleteNode(binaryTree** root, binaryTree* node) {
    binaryTree* parent = node->parent;
    if (parent) {
        if (parent->left == node) parent->left = NULL;
        else parent->right = NULL;
    } else *root = NULL;

    freeTree(node);
}

void preorder(binaryTree* root) {
    if (root != NULL) {
        printf("%d:%d ", root->index, root->data);
        preorder(root->left);
        preorder(root->right);
    }
}

void levelorder(binaryTree* root) {
    if (!root) return;
    binaryTree* queue[100];
    int front = 0, back = 0;
    queue[back++] = root;
    while (front < back) {
        binaryTree* node = queue[front++];
        printf("%d:%d ", node->index, node->data);
        if (node->left) queue[back++] = node->left;
        if (node->right) queue[back++] = node->right;
    }
}

void set_color(int color) {
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE); //получение дескриптора
    SetConsoleTextAttribute(hConsole, color); //установка цвета
}

void clearInputBuffer(void) {
    int c;
    while ((c = getchar()) != '\n' && c != EOF);
}

void nodeCreating (binaryTree** root) {
    if (*root != NULL) {
        system("cls");
        printf("Корень уже существует! Хотите удалить и создать новый? (Y/N)");
        int ch = _getch();
        if (ch == 'Y' || ch == 'y') {
            freeTree(*root);
            *root = NULL;
        } else return;
    }
    system("cls");
    printf("Введите корень:\n");
    int value;
    if (scanf("%d", &value) == 1) {
        *root = createNode(0, value);
        printf("Корень создан! Нажмите для продолжения...\n");
    } else {
        printf("Ошибка ввода!\n");
        clearInputBuffer();
    }
    _getch();
}

void nodeAdding (binaryTree* root, int cnt) {
    if (!root) {
        system("cls");
        printf("Сначала создайте корень!\n");
        _getch();
        return;
    }

    system("cls");
    printf("Введите число для нового узла: ");
    int value;
    if (scanf("%d", &value) != 1) {
        printf("\nОшибка ввода!\n");
        clearInputBuffer;
        _getch();
        return;
    }
    binaryTree* parent = findInsertionPoint(root);
    if (parent) {
        int index = 0; //поиск свободного индекса
        for (int i = 0; i <= cnt; i++) {
            if (!findNodeByValue(root, i, '0')) index = i;
        }
        binaryTree* newNode = createNode(index, value);
        newNode->parent = parent; //привязка узла к родителю
        if (parent->left == NULL) {
            parent->left = newNode;
        } else {
            parent->right = newNode;
        }
        printf("Узел %d добавлен! Нажмите для продолжения...\n", value);
    } else {
        printf("Не удалось найти место для вставки. Нажмите для продолжения...\n");
    }
    _getch();
}

void nodeDeleting (binaryTree** root) {
    system("cls");
    if (!*root) {
        printf("Сначала создайте корень!\n");
        _getch();
        return;
    }
    printf("[1] - Удалить по index\n");
    printf("[2] - Удалить по data\n");
    printf("[3] - Отмена\n");
    printf("Выберите действие: ");
    int choise = _getch();
    system("cls");

    if (choise == '1') printf("Введите index для удаления: ");
    else if (choise == '2') printf("Введите data для удаления: ");
    else if (choise == '3') {
        printf("Действие отменено. Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    } else {
        printf("Неверный выбор. Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    }
    int value;
    if (scanf("%d", &value) != 1) {
        printf("Ошибка ввода! Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    }
    binaryTree* node = findNodeByValue(*root, value, choise);
    if (node) {
        deleteNode(&*root, node);
        printf("Узел удалён.\n");
    } else printf("Узел не найден.\n");
    _getch();
}

void nodePrinting (binaryTree* root) {
    system("cls");
    if (!root) {
        printf("Сначала создайте корень!\n");
        _getch();
        return;
    }
    printf("[1] - Вывод от левого к правому\n");
    printf("[2] - Вывод по уровням\n");
    printf("[3] - Отмена\n");
    printf("Выберите действие: ");
    int choise = _getch();
    system("cls");

    if (choise == '1') preorder(root);
    else if (choise == '2') levelorder(root);
    else if (choise == '3') printf("Действие отменено. Нажмите для продолжения...");
    else printf("Неверный выбор. Нажмите для продолжения...");
    _getch();
}

void nodeSearching(binaryTree* root) {
    system("cls");
    if (!root) {
        printf("Сначала создайте корень!\n");
        _getch();
        return;
    }
    printf("[1] - Найти по index\n");
    printf("[2] - Найти по data\n");
    printf("[3] - Отмена\n");
    printf("Выберите действие: ");
    int choise = _getch();
    system("cls");

    if (choise == '1') printf("Введите index: ");
    else if (choise == '2') printf("Введите data: ");
    else if (choise == '3') {
        printf("Действие отменено. Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    } else {
        printf("Неверный выбор. Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    }
    int value;
    if (scanf("%d", &value) != 1) {
        printf("Ошибка ввода! Нажмите для продолжения...");
        clearInputBuffer;
        _getch();
        return;
    }
    binaryTree* node = findNodeByValue(root, value, choise);
    if (node) {
        printf("Узел найден: %d:%d\n", node->index, node->data);
    } else printf("Узел не найден.\n");
    _getch();
}

int main(void) {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);

    binaryTree* root = NULL;
    int mN = 0;

    while (1) {
        system("cls");

        const char* menu_items[6] = {
            "[1] - создание бинарного дерева",
            "[2] - добавление элементов",
            "[3] - удаление элементов",
            "[4] - вывод элементов дерева",
            "[5] - поиск по индексу / по значению",
            "[6] - Выход"
        };

        // Вывод пунктов меню
        for (int i = 0; i < 6; ++i) {
            if (mN == i) {
                set_color(10);
            } else {
                set_color(7);
            }

            printf("%s\n", menu_items[i]);
        }
        int cnt = countNodes(root);
        set_color(9);
        printf("\nСчётчик = %d\n", cnt);

        set_color(10);
        printf("Сейчас выбрано: %d\n", mN+1);

        set_color(7);

        int key = _getch();

        // Спец. клавиши
        if (key == 224 || key == 0) {
            key = _getch();
            if (key == 72) {
                mN--;
                if (mN < 0) mN = 5;
            } else if (key == 80) {
                mN++;
                if (mN > 5) mN = 0;
            }
        } else if (key == 13) {
            switch (mN) {
                case 0:
                    nodeCreating(&root);
                    break;
                case 1:
                    nodeAdding(root, cnt);
                    break;
                case 2:
                    nodeDeleting(&root);
                    break;
                case 3:
                    nodePrinting(root);
                    break;
                case 4:
                    nodeSearching(root);
                    break;
                case 5:
                    system("cls");
                    printf("Выход из программы...\n");
                    freeTree(root);
                    exit(0);
            }
        } else if (key == 27 || key == 'q' || key == 'Q') {
            system("cls");
            set_color(7);
            printf("Выход из программы...\n");
            freeTree(root);
            break;
        } else if (key >= '1' && key <= '6') {
                mN = key - '1';
            }
    }
    return 0;
}