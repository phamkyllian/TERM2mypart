import pandas as pd

def install_data():
    data = pd.read_csv("bfi_officiel.csv", index_col=0)
    questions = pd.read_csv("bfi_dictionary_officiel.csv", index_col=0)
    return data, questions

def info_data(data,questions):
    print(data.shape)
    print(questions.shape)
    print(data.isna().sum())
    print(data.describe())

def filtered_data(data):
    filtred = data[data["age"] >=5].copy()
    print(filtred.shape)

    dimensions = ["A","C","E","N","O"]
    rows_to_keep = []

    for index,row in data.iterrows():
        keep = True 
        for dimension in dimensions:
            nb_answers = 0
            for i in range(1,6):
                item = dimension + str(i)
                if not pd.isna(row[item]):
                    nb_answers +=1
            if nb_answers < 4:
                keep = False
                break
        if keep:
            rows_to_keep.append(index)
    filtered = data.loc[rows_to_keep].copy()
    print(filtered.shape)
    return filtred
    
def score():
    pass


def main ():
    data, questions = install_data()
    # info_data(data,questions)
    filtered_data(data)

main()