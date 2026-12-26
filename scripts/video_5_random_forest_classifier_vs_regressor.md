# Video 5: Random Forest Classifier vs Regressor (House Prices)

- **ID:** `video_5_random_forest_classifier_vs_regressor`
- **Topic:** Random Forests for predicting house prices
- **Paper:** Random Forests — Leo Breiman (2001)
- **Link:** https://doi.org/10.1023/A:1010933404324
- **Status:** Completed

## Script

Imagine you want to predict the price of a house without asking a real estate expert. How can a computer make a surprisingly accurate guess?

A Random Forest learns from thousands of houses that already sold. Each house comes with features like square footage, bedrooms, age, and the final sale price.

Inside the forest, each decision tree asks simple questions about that house. Is it larger than two thousand square feet? Does it have more than three bedrooms?

By following those questions, the house lands in a leaf with similar homes. That leaf gives one price estimate.

But one tree is not enough. A Random Forest builds many different trees, each trained on a different random sample of houses.

Every tree gives its own estimate for the same house. Then the forest averages those estimates into one final predicted price.

That is why Random Forests are so useful for house price prediction. If you want to explore the original research, the paper is linked in the description. Click subscribe to follow Explain This Paper for more simple machine learning breakdowns.
