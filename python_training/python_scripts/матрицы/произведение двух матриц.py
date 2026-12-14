def multiply_matrices(A, B):
    """
    Перемножает две матрицы A и B.
    
    Условие: количество столбцов A == количество строк B.
    Возвращает новую матрицу C = A * B.
    """
    n = len(A)        # строки A
    m = len(A[0])     # столбцы A
    p = len(B)        # строки B
    q = len(B[0])     # столбцы B

    if m != p: raise ValueError("Число столбцов первой матрицы должно быть равно числу строк второй матрицы!")

    # Инициализируем результирующую матрицу нулями
    C = [[0] * q for _ in range(n)]

    # Вычисляем произведение
    for i in range(n):
        for j in range(q):
            for k in range(m):
                C[i][j] += A[i][k] * B[k][j]
    
    return C

def read_matrix(n, m):
    matrix = []
    for _ in range(n):
        row = list(map(int, input().split()))
        if len(row) != m: raise ValueError(f"Ожидалось {m} чисел в строке")
        matrix.append(row)
    return matrix

def print_matrix(matrix):
    for row in matrix: print(' '.join(f"{x:>3}" for x in row))

# Считываем первую матрицу
print("Введите размеры первой матрицы (n m):")
n, m = map(int, input().split())
print("Введите первую матрицу:")
A = read_matrix(n, m)

# Считываем вторую матрицу
print("Введите размеры второй матрицы (p q):")
p, q = map(int, input().split())
print("Введите вторую матрицу:")
B = read_matrix(p, q)

try:
    print("\nРезультат умножения:")
    print_matrix(multiply_matrices(A, B))
except ValueError as e:
    print("Ошибка:", e)
"""
Ввод:
2 3

1 2 3
4 5 6

3 2

7 8
9 10
11 12
Вывод:
58 64
139 154
"""
