import pandas as pd
import math
import numpy as np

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
    
def reversed_data(data):
    reversed_items = ["A1","C4","C5","E1","E2","O2","O5"]
    for index, row in data.iterrows():
        for item in reversed_items:
            value = row[item]
            if not pd.isna(value):
                data.at[index,item] = 7-value
    return data

def score(data):
    dimensions = ["A", "C", "E", "N", "O"]
    scores = pd.DataFrame(index=data.index, columns=dimensions, dtype=float)
    for index, row in data.iterrows():
        for dim in dimensions:
            total = 0
            nb_answers = 0
            for i in range(1, 6):
                value = row[dim + str(i)]
                if not pd.isna(value):
                    total += value
                    nb_answers += 1
            scores.at[index, dim] = total / nb_answers
    return scores
    
def compute_reference(scores):
    dimensions = ["A", "C", "E", "N", "O"]
    n = len(scores)
    means = {}
    stds = {}

    # 1. mean and standard deviation of each dimension
    for dimension in dimensions:
        total = 0
        for value in scores[dimension]:
            total += value
        means[dimension] = total / n

        squares = 0
        for value in scores[dimension]:
            squares += (value - means[dimension]) ** 2
        stds[dimension] = math.sqrt(squares / (n - 1))

    # 2. table: one row per dimension, columns mean, std, then the correlations
    reference = pd.DataFrame(index=dimensions, columns=["mean", "std"] + dimensions, dtype=float)

    for dimension1 in dimensions:
        reference.at[dimension1, "mean"] = means[dimension1]
        reference.at[dimension1, "std"] = stds[dimension1]

        # 3. correlation between dimension1 and each dimension
        for dimension2 in dimensions:
            cov = 0
            for index, row in scores.iterrows():
                cov += (row[dimension1] - means[dimension1]) * (row[dimension2] - means[dimension2])
            cov = cov / (n - 1)
            reference.at[dimension1, dimension2] = cov / (stds[dimension1] * stds[dimension2])

    return reference

def clip_profile(profile):
    # bring each score back into [1, 6]
    clipped = []
    for value in profile:
        if value < 1:
            value = 1
        elif value > 6:
            value = 6
        clipped.append(round(value, 1))
    return clipped


def generate_multivariate(reference, n_agents, seed):
    DIMENSIONS = ["A", "C", "E", "N", "O"]
    rng = np.random.default_rng(seed)

    # 1. read the human reference
    means = reference["mean"].values
    stds = reference["std"].values
    corr = reference[DIMENSIONS].values

    # 2. build the covariance matrix: cov(i, j) = corr(i, j) * std(i) * std(j)
    cov = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            cov[i, j] = corr[i, j] * stds[i] * stds[j]

    # 3. draw the agents one by one
    profiles = []
    for k in range(n_agents):
        profile = rng.multivariate_normal(means, cov)
        profiles.append(clip_profile(profile))          

    return pd.DataFrame(profiles, columns=DIMENSIONS)

def generate_bootstrap(scores, n_agents, seed):
    DIMENSIONS = ["A", "C", "E", "N", "O"]
    rng = np.random.default_rng(seed)
    profiles = []
    source_ids = []

    for k in range(n_agents):
        position = rng.integers(0, len(scores))       
        profiles.append(scores.iloc[position].values) 
        source_ids.append(scores.index[position])     

    agents = pd.DataFrame(profiles, columns=DIMENSIONS)
    agents["source_id"] = source_ids
    return agents

def generate_independent(reference, n_agents, seed):
    DIMENSIONS = ["A", "C", "E", "N", "O"]
    rng = np.random.default_rng(seed)
    profiles = []

    for k in range(n_agents):
        profile = []
        for dim in DIMENSIONS:  
            mean = reference.at[dim, "mean"]
            std = reference.at[dim, "std"]
            profile.append(rng.normal(mean, std))
        profiles.append(clip_profile(profile))

    return pd.DataFrame(profiles, columns=DIMENSIONS)

def main ():
    data, questions = install_data()
    # info_data(data,questions)
    filtered_data(data)
    data = reversed_data(data)
    data_scores = score(data)
    reference = compute_reference(data_scores)
    # item_agents = generate_multivariate(reference,500,42)
    # item_agents = generate_bootstrap(data_scores,500,42)
    item_agents = generate_independent(reference,500,42)
    print(item_agents)

main()