
/*
 * Lab 03 - Week 8: Nested loops
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define GRID_K 5

int main(void)
{
    int rows, cols;
    int r, c;
    int value;
    int sum = 0;

    /* Read number of rows and columns */
    scanf("%d", &rows);
    scanf("%d", &cols);

    /* Validate dimensions */
    if (rows < 1 || rows > 9 || cols < 1 || cols > 9)
    {
        printf("Error: invalid size\n");
        return 0;
    }

    /* Generate the grid using nested loops */
    for (r = 1; r <= rows; r++)
    {
        printf("Row %d:", r);

        for (c = 1; c <= cols; c++)
        {
            value = (r * c) + GRID_K;

            printf(" %d", value);

            sum += value;
        }

        printf("\n");
    }

    /* Display sum of all cells */
    printf("Sum: %d\n", sum);

    return 0;
}
