import pandas as pd

def install_data():
    data = pd.read_csv("bfi_officiel.csv", index_col=0)
    questions = pd.read_csv("bfi_dictionary_officiel.csv", index_col=0)
    return data, questions

def test_data(data,questions):
    if data.shape != (2800,28):
        raise ValueError("Mauvaise dimension de data")
    if questions.shape != (2800,28):
        raise ValueError("Mauvaise dimension de questions")
    
def 