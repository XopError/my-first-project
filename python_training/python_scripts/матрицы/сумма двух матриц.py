def matrix_sum(matrix1, matrix2):
    """
    Возвращает сумму двух матриц одинакового размера.
    """
    if not matrix1 or not matrix2:
        raise ValueError("Матрицы не должны быть пустыми")
    
    if len(matrix1) != len(matrix2) or any(len(row1) != len(row2) for row1, row2 in zip(matrix1, matrix2)):
        raise ValueError("Матрицы должны иметь одинаковые размеры")
    
    return [
        [matrix1[i][j] + matrix2[i][j] for j in range(len(matrix1[i]))]
        for i in range(len(matrix1))
    ]


def read_matrix(n, m):
    """Считывает матрицу размером n×m из стандартного ввода."""
    matrix = []
    for _ in range(n):
        row = list(map(int, input().split()))
        if len(row) != m: raise ValueError(f"Ожидалось {m} чисел в строке")
        matrix.append(row)
    return matrix


def print_matrix(matrix):
    """Выводит матрицу построчно."""
    for row in matrix: print(' '.join(f"{x:>3}" for x in row))


# Считываем размеры
n, m = map(int, input().split())
    
# Считываем матрицы
matrix1 = read_matrix(n, m)
matrix2 = read_matrix(n, m)

# Выводим результат
print_matrix(matrix_sum(matrix1, matrix2))

"""
Ввод:
3 4

1   2   4    7 
3   5   8   10 
6   9  11 12

1   2   4    7 
3   5   8   10 
6   9  11 12
Вывод:
  2   4   8  14
  6  10  16  20
 12  18  22  24
"""
