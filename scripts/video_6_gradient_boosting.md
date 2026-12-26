# Video 6: Gradient Boosting Explained With House Prices

- **ID:** `video_6_gradient_boosting`
- **Topic:** Gradient Boosting vs Random Forest
- **Paper:** Greedy Function Approximation: A Gradient Boosting Machine — Jerome H. Friedman
- **Link:** https://doi.org/10.1214/aos/1013203451
- **Status:** Completed

## Script

Imagine you're trying to predict the price of a house. Your first guess probably won't be perfect, but what if you could keep correcting your mistakes?

Gradient Boosting starts with one simple decision tree. It makes an initial prediction, then measures how far away that prediction is from the real answer.

Instead of building lots of independent trees, the next tree focuses only on correcting that error.

A third tree corrects the remaining mistake. Then another tree fixes what's left after that.

Each new tree learns from the mistakes made by all the previous trees. Little by little, the prediction becomes more accurate.

That's the biggest difference from Random Forest. Random Forest builds many trees independently and averages them. Gradient Boosting builds trees one after another, with every new tree correcting the errors of the previous ones.

If you'd like to explore the research yourself, read more at projecteuclid.org. The full paper is linked in the description.
