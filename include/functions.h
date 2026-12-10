#ifndef FUNCTIONS_H
#define FUNCTIONS_H

#define KIOTO_PI 3.14159265

double plot_area(double length, double width);          /* length * width */
double tank_volume(double radius, double height);       /* cylinder, metres in, LITRES out */
double average3(double first, double second, double third);
int    clamp_pct(int value);                            /* limit to 0..100 */
long   factorial(int n);                                /* recursive; -1 if n < 0 */
int    next_ticket(void);                               /* TICKET_START, then + TICKET_STEP each call */
double season_fee(double hectares);                     /* FEE_BASE + FEE_HA * hectares */
void   print_stars(int count);                          /* count '*' then newline */

#endif
