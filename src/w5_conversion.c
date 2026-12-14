
/*
 * Lab 03 - Week 5: Variables, constants and conversion
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define PLOT_HA 3.5

int main(void)
{
    double rainfall_mm;
    double volume_m3;
    double litres;
    double inches;

    /* Read and validate rainfall input */
    if (scanf("%lf", &rainfall_mm) != 1) {
        printf("Error: invalid input\n");
        return 1;
    }

    /* Perform calculations */
    volume_m3 = rainfall_mm * PLOT_HA * 10.0;
    litres = volume_m3 * 1000.0;
    inches = rainfall_mm / 25.4;

    /* Display results to 2 decimal places */
    printf("Volume_m3: %.2f\n", volume_m3);
    printf("Litres: %.2f\n", litres);
    printf("Inches: %.2f\n", inches);

    return 0;
}

