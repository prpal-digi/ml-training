from pyspark.ml.feature import Tokenizer, HashingTF, IDF
import pickle

class TextVectorizer:
    def __init__(self, input_col, output_col, artifact_path, mode="inference"):
        self.input_col = input_col
        self.output_col = output_col
        self.artifact_path = artifact_path
        self.mode = mode

    def transform(self, df):
        tokenizer = Tokenizer(inputCol=self.input_col, outputCol="tokens")
        words_df = tokenizer.transform(df)

        if self.mode == "training":
            # TF-IDF fitting logic
            hashing_tf = HashingTF(inputCol="tokens", outputCol="raw_features", numFeatures=1000)
            tf_df = hashing_tf.transform(words_df)
            
            idf = IDF(inputCol="raw_features", outputCol=self.output_col)
            idf_model = idf.fit(tf_df)
            
            # Save the IDF model for FastAPI/Inference
            # idf_model.save(self.artifact_path + "/tfidf.model") 
            return idf_model.transform(tf_df)
        else:
            # Load existing model and transform CDC data
            pass