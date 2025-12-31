import pandas as pd
from sentence_transformers import SentenceTransformer
import numpy as np
import os

DATA_PATH = '../data'
SAMPLE_SIZE = 1000
MODEL_ID = 'all-MiniLM-L6-v2'

SAMPLE_PASSAGES = [
    "Paris is the capital and most populous city of France.",
    "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris.",
    "Machine learning is a subset of artificial intelligence that focuses on data and algorithms.",
    "Python is a high-level programming language widely used for web development and data science.",
    "A GPU (Graphics Processing Unit) is specialized electronic circuit designed to rapidly manipulate memory.",
    "The Roman Empire was one of the largest empires in ancient history.",
    "Quantum mechanics is a fundamental theory in physics describing nature at atomic scales.",
    "Healthy breakfast ideas include oatmeal, eggs, yogurt, and fresh fruits.",
    "The flu symptoms typically include fever, cough, sore throat, and body aches.",
    "Italy is famous for its art, culture, cuisine, and historical landmarks.",
    "FastAPI is a modern web framework for building APIs with Python based on type hints.",
    "Docker containers provide lightweight virtualization for application deployment.",
    "React is a JavaScript library for building user interfaces.",
    "Vector databases enable semantic search by storing and querying embeddings.",
    "FAISS is a library for efficient similarity search developed by Facebook AI Research.",
    "Qdrant is a vector database with built-in support for metadata filtering.",
    "Natural language processing enables computers to understand human language.",
    "Deep learning models use neural networks with multiple layers.",
    "Cloud computing provides on-demand access to computing resources.",
    "Microservices architecture breaks applications into small independent services.",
    "REST APIs use HTTP methods for web service communication.",
    "SQL databases store data in tables with predefined schemas.",
    "NoSQL databases offer flexible schema design for unstructured data.",
    "Git is a distributed version control system for tracking code changes.",
    "Continuous integration automates code testing and integration.",
    "Kubernetes orchestrates containerized application deployment.",
    "TensorFlow is an open-source machine learning framework.",
    "PyTorch is a popular deep learning library developed by Facebook.",
    "Transformers revolutionized natural language processing tasks.",
    "BERT is a pre-trained language model for NLP tasks.",
    "GPT models generate human-like text using transformer architecture.",
    "Computer vision enables machines to interpret visual information.",
    "Reinforcement learning trains agents through trial and error.",
    "Data preprocessing cleans and transforms raw data for analysis.",
    "Feature engineering creates relevant features from raw data.",
    "Cross-validation evaluates model performance on different data splits.",
    "Overfitting occurs when models memorize training data.",
    "Regularization techniques prevent overfitting in machine learning.",
    "Gradient descent optimizes model parameters iteratively.",
    "Backpropagation computes gradients for neural network training.",
    "Convolutional neural networks excel at image processing tasks.",
    "Recurrent neural networks process sequential data.",
    "Attention mechanisms help models focus on relevant information.",
    "Transfer learning reuses pre-trained models for new tasks.",
    "Ensemble methods combine multiple models for better predictions.",
    "Random forests use multiple decision trees for classification.",
    "Support vector machines find optimal decision boundaries.",
    "K-means clustering groups similar data points together.",
    "Principal component analysis reduces data dimensionality.",
    "Time series forecasting predicts future values from historical data.",
    "Anomaly detection identifies unusual patterns in data.",
    "Recommendation systems suggest relevant items to users.",
    "A/B testing compares different versions of products.",
    "Data visualization presents information in graphical format.",
    "Statistical hypothesis testing validates research claims.",
    "Correlation measures relationships between variables.",
    "Linear regression models relationships with straight lines.",
    "Logistic regression predicts binary outcomes.",
    "Neural networks mimic brain structure for learning.",
    "Activation functions introduce non-linearity in networks.",
    "Batch normalization stabilizes neural network training.",
    "Dropout prevents overfitting by randomly disabling neurons.",
    "Learning rate controls optimization step size.",
    "Loss functions measure model prediction errors.",
    "Precision measures true positive prediction accuracy.",
    "Recall measures ability to find all positive instances.",
    "F1 score combines precision and recall metrics.",
    "ROC curves visualize classifier performance.",
    "Confusion matrix shows classification results.",
    "Hyperparameter tuning optimizes model configuration.",
    "Grid search exhaustively tests parameter combinations.",
    "Random search samples parameter space randomly.",
    "Bayesian optimization uses probabilistic models for tuning.",
    "Early stopping prevents overfitting during training.",
    "Data augmentation artificially increases training data.",
    "Normalization scales features to similar ranges.",
    "Standardization transforms data to zero mean and unit variance.",
    "One-hot encoding converts categories to binary vectors.",
    "Embedding layers map discrete values to dense vectors.",
    "Word2Vec learns word representations from text.",
    "GloVe creates word vectors from co-occurrence statistics.",
    "LSTM networks handle long-term dependencies in sequences.",
    "GRU networks simplify LSTM architecture.",
    "Encoder-decoder models translate sequences.",
    "Sequence-to-sequence models map input to output sequences.",
    "Named entity recognition identifies entities in text.",
    "Part-of-speech tagging labels word grammatical roles.",
    "Sentiment analysis determines text emotional tone.",
    "Text classification categorizes documents by topic.",
    "Topic modeling discovers themes in document collections.",
    "Information retrieval finds relevant documents for queries.",
    "Question answering systems extract answers from text.",
    "Text summarization condenses documents to key points.",
    "Machine translation converts text between languages.",
    "Speech recognition transcribes audio to text.",
    "Text-to-speech synthesizes audio from text.",
    "Object detection locates objects in images.",
    "Image segmentation divides images into regions.",
    "Face recognition identifies individuals from images.",
    "Optical character recognition extracts text from images.",
    "Generative adversarial networks create realistic synthetic data.",
]

def prepare_data():
    print(f"Loading Model '{MODEL_ID}'...")
    model = SentenceTransformer(MODEL_ID)
    
    passages = SAMPLE_PASSAGES * 10
    passages = passages[:SAMPLE_SIZE]
    ids = list(range(len(passages)))
    
    print(f"Loaded {len(passages)} passages.")
    
    print("Saving metadata to CSV...")
    df = pd.DataFrame({'id': ids, 'text': passages})
    df.to_csv(f'{DATA_PATH}/passages.csv', index=False)
    
    print("Encoding Embeddings...")
    embeddings = model.encode(passages, show_progress_bar=True)
    
    print("Saving numpy arrays...")
    np.save(f'{DATA_PATH}/embeddings.npy', embeddings)
    np.save(f'{DATA_PATH}/ids.npy', np.array(ids))
    
    print(f"Success! Saved {embeddings.shape} embeddings to {DATA_PATH}")

if __name__ == "__main__":
    os.makedirs(DATA_PATH, exist_ok=True)
    prepare_data()
