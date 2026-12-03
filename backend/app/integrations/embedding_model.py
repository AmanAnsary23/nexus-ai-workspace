# from langchain_huggingface import HuggingFaceEmbeddings

# def get_embedding_model():
#     embeddings = HuggingFaceEmbeddings(
#         model_name = "sentence-transformers/all-MiniLM-L6-v2"
#     )

#     return embeddings


import torch
import torch.nn.functional as F

from transformers import AutoTokenizer, AutoModel


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MAX_SEQ_LENGTH = 256
BATCH_SIZE = 32


class MiniLMEmbeddingModel:

    def __init__(self):
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            local_files_only=True
        )

        self.model = AutoModel.from_pretrained(
            MODEL_NAME,
            local_files_only=True
        )

        self.model.to(self.device)
        self.model.eval()

    def _encode(self, texts):

        if not texts:
            return []

        all_embeddings = []

        for start in range(0, len(texts), BATCH_SIZE):

            batch_texts = texts[start:start + BATCH_SIZE]

            encoded_input = self.tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=MAX_SEQ_LENGTH,
                return_tensors="pt"
            )

            encoded_input = {
                key: value.to(self.device)
                for key, value in encoded_input.items()
            }

            with torch.inference_mode():

                model_output = self.model(**encoded_input)

                token_embeddings = model_output.last_hidden_state

                attention_mask = encoded_input[
                    "attention_mask"
                ]

                mask = attention_mask.unsqueeze(-1).expand(
                    token_embeddings.size()
                ).to(token_embeddings.dtype)

                sum_embeddings = torch.sum(
                    token_embeddings * mask,
                    dim=1
                )

                sum_mask = torch.clamp(
                    mask.sum(dim=1),
                    min=1e-9
                )

                mean_embeddings = sum_embeddings / sum_mask

                normalized_embeddings = F.normalize(
                    mean_embeddings,
                    p=2,
                    dim=1
                )

            all_embeddings.extend(
                normalized_embeddings.cpu().tolist()
            )

        return all_embeddings

    def embed_documents(self, texts):
        return self._encode(texts)

    def embed_query(self, text):
        return self._encode([text])[0]


_embedding_model = None


def get_embedding_model():

    global _embedding_model

    if _embedding_model is None:
        _embedding_model = MiniLMEmbeddingModel()

    return _embedding_model