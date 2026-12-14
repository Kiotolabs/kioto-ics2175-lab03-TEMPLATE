
/*
 * Lab 03 - Week 7: Selection with if / else-if
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define T_DRY 24
#define T_LOW 42
#define T_ADEQ 62
#define TEMP_MIN 29

int main(void)
{
    int moisture;
    int temperature;

    /* Read input */
    if (scanf("%d%d", &moisture, &temperature) != 2) {
        printf("Error: invalid input\n");
        return 1;
    }

    /* Validate moisture range */
    if (moisture < 0 || moisture > 100) {
        printf("Error: out of range\n");
        return 1;
    }

    /* Classify soil moisture */
    if (moisture < T_DRY) {
        printf("Class: Dry\n");

        printf("Irrigate: Yes\n");
    }
    else if (moisture < T_LOW) {
        printf("Class: Low\n");

        if (temperature >= TEMP_MIN) {
            printf("Irrigate: Yes\n");
        }
        else {
            printf("Irrigate: No\n");
        }
    }
    else if (moisture < T_ADEQ) {
        printf("Class: Adequate\n");

        printf("Irrigate: No\n");
    }
    else {
        printf("Class: Wet\n");

        printf("Irrigate: No\n");
    }

    return 0;
}

