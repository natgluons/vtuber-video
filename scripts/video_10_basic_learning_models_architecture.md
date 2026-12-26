# Video 10: Basic Learning Models Architecture

- **ID:** `video_10_basic_learning_models_architecture`
- **Topic:** Comparing core ML model architectures (regression, trees, forests, k-means, neural nets)
- **Source:** Explain This Paper
- **Status:** Completed

## Script

Machine learning models can look very different on the inside, but most of them follow one simple pattern. Data goes in, the model transforms that data, and a prediction comes out.

In this video, we will compare several basic learning models by focusing on architecture rather than code. We will look at linear regression, logistic regression, decision trees, random forests, k means clustering, and a basic neural network.

The goal is not to memorize formulas. The goal is to see what kind of structure each model uses to learn from data, and why those structures behave differently.

Start with the full machine learning pipeline. We collect examples, turn them into features, send those features through a model architecture, calculate an output, and compare that output with reality.

When the task is supervised learning, the model receives both inputs and correct answers during training. When the task is unsupervised learning, the model only receives the inputs and must discover structure on its own.

Linear regression is the simplest place to start. Its architecture is almost just a weighted sum. Each feature gets multiplied by a weight. Then the model adds those weighted features together with a bias term to produce one continuous number. That is why linear regression feels so transparent. Every input feature pushes the final prediction up or down in a straight line. If you imagine house price prediction, square footage might add value, age might subtract value, and location quality might add even more. The architecture is shallow, direct, and easy to interpret. But linear regression only works well when the target is continuous and the relationship is roughly linear. It does not naturally create categories like yes or no.

Logistic regression keeps almost the same front half. It still computes a weighted sum from the input features. The main architectural difference is the output layer. Instead of leaving the score as any real number, logistic regression passes that score through a sigmoid curve. That sigmoid squeezes the output into a probability between zero and one. Now the model can answer questions like will a customer churn, will an email be spam, or will a transaction be fraudulent. So linear regression and logistic regression share a very similar shape. The difference is mostly in what the final node means.

Now switch to decision trees. They use a completely different architecture. Instead of one weighted equation, they build a branching structure of questions. At each internal node, the model checks one feature threshold. Is age greater than thirty. Is income below fifty thousand. Is the pixel darker than this value. Every example travels down one path until it reaches a leaf. That leaf stores the prediction, either a class label or an average numeric value. The strength of the tree architecture is that it naturally handles nonlinear rules. The weakness is that a single tree can become unstable, because small data changes may produce a very different set of branches.

Random forest keeps the tree idea, but changes the overall architecture from one tree to many trees working together. Each tree sees a slightly different random sample of the training data, and often a random subset of features. This makes the trees less correlated. During prediction, all trees vote or average their answers. The forest architecture trades interpretability for stability, and often delivers stronger performance than a single tree.

Notice the pattern here. Linear and logistic regression depend on one global equation. Trees depend on conditional routing. Random forests depend on an ensemble of many routed predictors.

Now switch to an unsupervised model. K means clustering has no labels to copy. Its architecture revolves around centroids. The model starts with a small number of center points. Every data point attaches to the closest center, then each center moves to the mean of its assigned points. That two step loop repeats again and again. Assign points. Move centroids. Assign points. Move centroids. The architecture is iterative rather than layered. K means is useful because the visual logic is intuitive. But it assumes clusters are roughly compact, and you must decide the number of clusters in advance.

Finally, consider a basic neural network. Its architecture is layered. Inputs feed into hidden units, hidden units feed into deeper hidden units, and the final layer produces the prediction. Inside each neuron, the computation still begins as a weighted sum. But after that sum, the network applies a nonlinear activation, which allows the architecture to stack many transformations instead of one. This is the key leap. A neural network can build intermediate representations. Early layers might detect simple patterns, while later layers combine them into more abstract concepts. Compared with linear regression, the network is far more flexible. Compared with decision trees, the network usually feels less interpretable. Compared with random forests, it often needs more data and tuning.

So when you compare architectures, ask three questions. How does information flow. Where does nonlinearity enter. And does the model rely on one predictor, many predictors, or iterative refinement. If information flows through one weighted path, you are usually looking at a regression style model. If information flows through branches, you are looking at a tree style model. If information flows through repeated centroid updates, you are looking at clustering. If information flows through stacked layers of activations, you are looking at a neural network.

No single architecture is universally best. Simpler models are easier to explain and debug. More complex architectures can capture richer structure, but they introduce more tuning, more variance, or more compute. That is the real mental model to keep. Machine learning models are different ways of organizing computation around data. Once you understand the architecture, the training objective and the prediction behavior become much easier to reason about.

Click subscribe to follow Explain This Paper for more AI and machine learning breakdowns.
