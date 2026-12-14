
/*
 * Lab 03 - Week 8: Sentinel-controlled loop
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define SENTINEL -5.0
#define CAP_MM 140.0
#define WET_MM 5.0

int main(void)
{
    double rainfall;
    double total = 0.0;
    double average = 0.0;
    double maximum = 0.0;

    int valid_days = 0;
    int skipped_days = 0;
    int wet_days = 0;

    /* Read rainfall values until sentinel is entered */
    while (scanf("%lf", &rainfall) == 1)
    {
        /* Stop when sentinel is encountered */
        if (rainfall == SENTINEL)
        {
            break;
        }

        /* Skip invalid rainfall values */
        if (rainfall < 0.0 || rainfall > CAP_MM)
        {
            skipped_days++;
            continue;
        }

        /* Process valid rainfall */
        total += rainfall;
        valid_days++;

        /* Find maximum rainfall */
        if (valid_days == 1 || rainfall > maximum)
        {
            maximum = rainfall;
        }

        /* Count wet days */
        if (rainfall >= WET_MM)
        {
            wet_days++;
        }
    }

    /* Calculate average */
    if (valid_days > 0)
    {
        average = total / valid_days;
    }

    /* Display results */
    printf("Days: %d Skipped: %d\n",
           valid_days, skipped_days);

    printf("Total: %.2f\n", total);
    printf("Average: %.2f\n", average);
    printf("Max: %.2f\n", maximum);
    printf("Wet_days: %d\n", wet_days);

    return 0;
}
