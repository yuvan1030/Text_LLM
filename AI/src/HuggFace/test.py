from transformers import pipeline

classifier = pipeline("sentiment-analysis")
result = classifier("I am enjoying using Hugging Face transformers!")
print(result)