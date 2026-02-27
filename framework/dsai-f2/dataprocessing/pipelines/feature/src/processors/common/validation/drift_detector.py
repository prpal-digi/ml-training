from pyspark.ml.stat import Correlation
from pyspark.ml.feature import VectorAssembler

class CorrelationFilter:
    def __init__(self, threshold=0.95):
        self.threshold = threshold

    def transform(self, df):
        # Identify numerical columns
        num_cols = [c for c, t in df.dtypes if t in ("double", "int", "float", "bigint")]
        if len(num_cols) < 2:
            return df

        # Assemble features into a vector for correlation matrix calculation
        assembler = VectorAssembler(inputCols=num_cols, outputCol="corr_features")
        assembled_df = assembler.transform(df)

        # Compute Pearson Correlation Matrix
        matrix = Correlation.corr(assembled_df, "corr_features").collect()[0][0]
        corr_matrix = matrix.toArray()

        cols_to_drop = set()
        for i in range(len(num_cols)):
            for j in range(i + 1, len(num_cols)):
                if abs(corr_matrix[i, j]) > self.threshold:
                    # Mark the second column of the pair for removal
                    cols_to_drop.add(num_cols[j])

        final_df = df.drop(*list(cols_to_drop))
        return final_df