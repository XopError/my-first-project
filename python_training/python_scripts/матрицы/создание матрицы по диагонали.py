def fill_diagonally(n, m):
    """
    Создаёт матрицу n×m, заполненную по диагоналям, как в условии.
    Возвращает заполненную матрицу.
    """
    matrix = [[0] * m for _ in range(n)]
    num = 1
    max_sum = n - 1 + m - 1  # максимальная сумма индексов
    
    for s in range(max_sum + 1):
        # i — индекс строки, j = s - i — индекс столбца
        # i должен быть в [0, n-1], j в [0, m-1]
        start_i = max(0, s - m + 1)
        end_i = min(s, n - 1)
        for i in range(start_i, end_i + 1):
            j = s - i
            if 0 <= j < m:
                matrix[i][j] = num
                num += 1
    return matrix


def print_matrix(matrix):
    """Печатает матрицу построчно с выравниванием."""
    for row in matrix:
        print(' '.join(f"{x:>3}" for x in row))


# Чтение входных данных
n, m = map(int, input().split())

# Создание и вывод матрицы
result = fill_diagonally(n, m)
print_matrix(result)
