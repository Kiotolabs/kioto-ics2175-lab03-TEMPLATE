/* Trusted test harness - do not edit. Calls your functions.c with graded inputs. */
#include <stdio.h>
#include <string.h>
#include "functions.h"

int main(void)
{
    char op[40];
    double a, b, c;
    int n, i;

    if (scanf("%39s", op) != 1) return 2;
    if (!strcmp(op, "plot_area") && scanf("%lf %lf", &a, &b) == 2)
        printf("plot_area: %.4f\n", plot_area(a, b));
    else if (!strcmp(op, "tank_volume") && scanf("%lf %lf", &a, &b) == 2)
        printf("tank_volume: %.4f\n", tank_volume(a, b));
    else if (!strcmp(op, "average3") && scanf("%lf %lf %lf", &a, &b, &c) == 3)
        printf("average3: %.4f\n", average3(a, b, c));
    else if (!strcmp(op, "clamp_pct") && scanf("%d", &n) == 1)
        printf("clamp_pct: %d\n", clamp_pct(n));
    else if (!strcmp(op, "factorial") && scanf("%d", &n) == 1)
        printf("factorial: %ld\n", factorial(n));
    else if (!strcmp(op, "season_fee") && scanf("%lf", &a) == 1)
        printf("season_fee: %.4f\n", season_fee(a));
    else if (!strcmp(op, "next_ticket") && scanf("%d", &n) == 1) {
        printf("next_ticket:");
        for (i = 0; i < n; i++) printf(" %d", next_ticket());
        printf("\n");
    } else if (!strcmp(op, "print_stars") && scanf("%d", &n) == 1) {
        printf("print_stars:\n");
        print_stars(n);
        printf("end\n");
    } else return 2;
    return 0;
}
