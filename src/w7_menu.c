
/*
 * Lab 03 - Week 7: Menu with switch
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

int main(void)
{
    char choice;
    double value;
    double result;

    /* Read menu letter and value */
    if (scanf(" %c", &choice) != 1 ||
        scanf("%lf", &value) != 1) {
        printf("Error: invalid input\n");
        return 1;
    }

    /* Perform conversion */
    switch (choice)
    {
        case 'N':
        case 'n':
            result = value * 9.0 / 5.0 + 32.0;
            break;

        case 'M':
        case 'm':
            result = value / 25.4;
            break;

        case 'V':
        case 'v':
            result = value * 2.47105;
            break;

        default:
            printf("Error: invalid choice\n");
            return 1;
    }

    printf("Result: %.2f\n", result);

    return 0;
}
