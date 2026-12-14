
/*
 * Lab 03 - Week 6: Operators and expressions
 * Name: Clement Lesuuda
 * Reg: ENB211-0013/2025
 */

#include <stdio.h>

#define SEED_PRICE 56
#define FERT_PRICE 1800
#define LABOUR_RATE 37.5
#define PACK_KG 8

int main(void)
{
    int seeds_kg;
    int fert_bags;
    double labour_hours;

    double seed_cost;
    double fert_cost;
    double labour_cost;
    double subtotal = 0.0;
    double vat;
    double total;

    int packs;
    int spare_kg;

    /* Read input */
    if (scanf("%d%d%lf", &seeds_kg, &fert_bags,
              &labour_hours) != 3) {
        return 1;
    }

    /* Calculate individual costs */
    seed_cost = seeds_kg * SEED_PRICE;
    fert_cost = fert_bags * FERT_PRICE;
    labour_cost = labour_hours * LABOUR_RATE;

    /* Calculate subtotal using compound assignment */
    subtotal += seed_cost;
    subtotal += fert_cost;
    subtotal += labour_cost;

    /* Calculate VAT and total */
    vat = subtotal * 0.16;
    total = subtotal + vat;

    /* Calculate seed packaging */
    packs = seeds_kg / PACK_KG;
    spare_kg = seeds_kg % PACK_KG;

    /* Display results */
    printf("Seed_cost: %.2f\n", seed_cost);
    printf("Fert_cost: %.2f\n", fert_cost);
    printf("Labour_cost: %.2f\n", labour_cost);
    printf("Subtotal: %.2f\n", subtotal);
    printf("VAT: %.2f\n", vat);
    printf("Total: %.2f\n", total);
    printf("Packs: %d\n", packs);
    printf("Spare_kg: %d\n", spare_kg);

    return 0;
}

