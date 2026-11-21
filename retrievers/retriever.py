# retrievers/retriever.py

class Retriever:

    def __init__(self, vectorstore):

        self.retriever = vectorstore.as_retriever(
            search_kwargs={"k": 5}
        )

    def retrieve(self, question):

        return self.retriever.invoke(question)