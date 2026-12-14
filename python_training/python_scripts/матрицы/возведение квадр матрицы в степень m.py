def multiply_matrices(A, B):
    """Умножает две квадратные матрицы одинакового размера."""
    n = len(A)
    # Создаём результирующую матрицу
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C


def identity_matrix(n):
    """Создаёт единичную матрицу размера n x n."""
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]

def matrix_power(matrix, power):
    """
    Возводит квадратную матрицу в неотрицательную целую степень.
    
    Аргументы:
        matrix — квадратная матрица (список списков)
        power — целое неотрицательное число
    
    Возвращает:
        новую матрицу = matrix^power
    """
    if power < 0: raise ValueError("Степень должна быть неотрицательной")
    
    n = len(matrix)
    if n == 0: return []

    # Проверка, что матрица квадратная
    for row in matrix:
        if len(row) != n: raise ValueError("Матрица должна быть квадратной")

    # Начинаем с единичной матрицы (нейтральный элемент)
    result = identity_matrix(n)
    base = [row[:] for row in matrix]  # копия исходной матрицы
    
    # Быстрое возведение в степень (опционально, но эффективно)
    # Здесь используем простой цикл для ясности
    for _ in range(power):
        result = multiply_matrices(result, base)
    
    return result

def read_sqr_matrix(n):
    matrix = [] # Считывает квадратную матрицу размера n x n.
    for _ in range(n):
        row = list(map(int, input().split()))
        if len(row) != n: raise ValueError(f"Ожидалось {m} чисел в строке")
        matrix.append(row)
    return matrix

def print_matrix(matrix):
    for row in matrix: print(' '.join(f"{x:>3}" for x in row))

if __name__ == "__main__":
    print("Введите размер квадратной матрицы n:")
    n = int(input())
    print(f"Введите элементы матрицы {n}x{n} (по строкам, через пробел):")
    A = read_sqr_matrix(n)
    
    print("Введите степень m (целое неотрицательное число):")
    m = int(input())
    
    try:
        print(f"\nМатрица в степени {m}:")
        print_matrix(matrix_power(A, m))
    except ValueError as e:
        print("Ошибка:", e)
"""
Ввод:
2
1 2
3 4
3
Вывод:
37 54
81 118
"""
