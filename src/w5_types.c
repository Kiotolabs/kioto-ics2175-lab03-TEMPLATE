
/*
 * Lab 03 - Week 5: Data types, casting and validation
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define BAG_KG 30

int main(void)
{
    int total_kg;
    int bag_count;
    char crop_code;

    int average_int;
    double average_real;
    int remainder;
    int bags_needed;
    int ascii_code;
    char next_character;

    /* Read and validate input */
    if (scanf("%d%d %c", &total_kg, &bag_count, &crop_code) != 3 ||
        total_kg < 0 || bag_count <= 0) {

        printf("Error: invalid input\n");
        return 1;
    }

    /* Perform calculations */
    average_int = total_kg / bag_count;

    average_real = (double)total_kg / bag_count;

    remainder = total_kg % bag_count;

    bags_needed = total_kg / BAG_KG +
                  (total_kg % BAG_KG != 0);

    ascii_code = (unsigned char)crop_code;

    next_character = (char)(crop_code + 1);

    /* Display results */
    printf("Average_int: %d\n", average_int);
    printf("Average_real: %.2f\n", average_real);
    printf("Remainder: %d\n", remainder);
    printf("Bags_needed: %d\n", bags_needed);
    printf("Ascii: %d\n", ascii_code);
    printf("Next: %c\n", next_character);

    return 0;
}

