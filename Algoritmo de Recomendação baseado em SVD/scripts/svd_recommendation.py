import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import mean_squared_error, mean_absolute_error

class MovieRecommendationSystem:

    def __init__(self, n_components=4, random_state=42):
        self.n_components = n_components
        self.random_state = random_state
        self.user_means = None
        self.global_mean = None
        self.svd = TruncatedSVD(n_components=n_components, random_state=random_state)

    def round_to_pattern(self, matriz):
        """Arredonda para o padrão 0.5, 1.0, 1.5, etc."""
        arredondado = np.round(matriz * 2) / 2
        arredondado[arredondado < 0.5] = 0.5
        arredondado[arredondado > 5.0] = 5.0
        return arredondado

    def preprocess_matrix(self, A):
        # Preprocessa a matriz para lidar com dados ausentes (sparsity).

        # 1. Calcula média global apenas dos valores existentes
        non_zero_values = A[A != 0]
        self.global_mean = np.mean(non_zero_values) if len(non_zero_values) > 0 else 2.75

        # 2. Calcula média de cada usuário
        self.user_means = np.zeros(A.shape[0])
        for i in range(A.shape[0]):
            user_ratings = A[i][A[i] != 0]
            if len(user_ratings) > 0:
                self.user_means[i] = np.mean(user_ratings)
            else:
                # Se usuário não tem ratings, usa média global
                self.user_means[i] = self.global_mean

        # 3. Cria matriz preenchida (sem zeros)
        # Substitui valores ausentes pela média do usuário
        A_filled = A.copy().astype(float)
        for i in range(A.shape[0]):
            mask_missing = (A[i] == 0)
            A_filled[i][mask_missing] = self.user_means[i]

        # 4. Normaliza subtraindo a média do usuário
        # Isso ajuda o SVD a focar nas preferências relativas
        A_norm = A_filled.copy()
        for i in range(A.shape[0]):
            A_norm[i] = A_filled[i] - self.user_means[i]

        return A_norm, A_filled

    def fit_predict(self, A):
        """Treina o modelo e faz predições"""

        print("Matriz original:")
        print(pd.DataFrame(A, columns=[f"Filme {j+1}" for j in range(A.shape[1])]))

        # Preprocessa a matriz PRIMEIRO
        A_norm, A_filled = self.preprocess_matrix(A)

        # Aplica SVD truncado
        U = self.svd.fit_transform(A_norm)
        Sigma = self.svd.singular_values_
        VT = self.svd.components_

        print(f"\nComponentes SVD: {self.n_components}")
        print(f"Variância explicada: {self.svd.explained_variance_ratio_.sum():.4f}")

        # Reconstrói a matriz
        A_pred = np.dot(U, np.dot(np.diag(Sigma), VT))

        # Adiciona as médias dos usuários de volta
        for i in range(A.shape[0]):
            A_pred[i] += self.user_means[i]

        # Limita aos valores válidos para evitar extremos
        A_pred = np.clip(A_pred, 0.5, 5.0)

        return A_pred, A_filled

    def evaluate(self, A_original, A_pred):
        """Avalia o modelo apenas nos valores conhecidos"""
        mask = A_original != 0
        if np.sum(mask) == 0:
            return 0, 0

        original_values = A_original[mask]
        predicted_values = A_pred[mask]

        rmse = np.sqrt(mean_squared_error(original_values, predicted_values))
        mae = mean_absolute_error(original_values, predicted_values)

        return rmse, mae

    def generate_recommendations(self, A_original, A_pred, top_n=3):
        """Gera recomendações para cada usuário"""
        recommendations = {}

        for user_idx in range(A_original.shape[0]):
            # Filmes não assistidos (valor 0 na matriz original)
            unrated_movies = np.where(A_original[user_idx] == 0)[0]

            if len(unrated_movies) > 0:
                # Pega as predições para filmes não assistidos
                user_predictions = [(movie_idx, A_pred[user_idx, movie_idx]) 
                                  for movie_idx in unrated_movies]

                # Ordena por rating predito
                user_predictions.sort(key=lambda x: x[1], reverse=True)

                # Pega os top_n
                top_recommendations = user_predictions[:top_n]
                recommendations[f"Usuário {user_idx + 1}"] = [
                    (f"Filme {movie_idx + 1}", rating) 
                    for movie_idx, rating in top_recommendations
                ]

        return recommendations

# Execução principal
def main():
    # Matriz A de usuários x filmes (valores 0 significam "sem nota")
    A = np.array([
        [4.0, 0, 0, 4.5, 3.0, 0, 2.0, 0],
        [5.0, 4.0, 0, 3.5, 0, 4.0, 0, 3.5],
        [0, 2.0, 4.0, 0, 2.5, 0, 3.5, 0],
        [4.0, 0, 2.5, 3.5, 0, 3.0, 0, 0],
        [0, 3.5, 0, 4.0, 4.5, 0, 2.0, 0],
        [1.5, 0, 3.0, 0, 3.0, 2.5, 0, 2.5],
        [0, 2.5, 0, 1.0, 0, 4.0, 4.5, 0],
        [3.0, 3.5, 0, 0, 2.0, 0, 2.5, 0],
        [0, 4.0, 3.0, 0, 1.5, 0, 0, 3.0],
        [2.5, 0, 3.5, 3.5, 0, 4.0, 0, 0],
    ])

    # Cria e treina o sistema de recomendação
    recommender = MovieRecommendationSystem(n_components=4)
    A_pred, A_filled = recommender.fit_predict(A)

    print("\n" + "="*60)
    print("RESULTADOS DA PREDIÇÃO")
    print("="*60)

    print("\nMatriz predita (valores contínuos):")
    print(pd.DataFrame(A_pred, columns=[f"Filme {j+1}" for j in range(A.shape[1])]).round(2))

    # Cria matriz final com valores arredondados apenas nas posições vazias
    A_final = A.copy().astype(float)
    mask_empty = (A == 0)
    A_final[mask_empty] = recommender.round_to_pattern(A_pred[mask_empty])

    print("\nMatriz final (com predições arredondadas e valores originais não nulos mantidos):")
    print(pd.DataFrame(A_final, columns=[f"Filme {j+1}" for j in range(A.shape[1])]))

    # Avaliação do modelo
    rmse, mae = recommender.evaluate(A, A_pred)
    print(f"\n" + "="*30)
    print("MÉTRICAS DE AVALIAÇÃO")
    print("="*30)
    print(f"RMSE: {rmse:.4f}")
    print(f"MAE: {mae:.4f}")

if __name__ == "__main__":
    main()
