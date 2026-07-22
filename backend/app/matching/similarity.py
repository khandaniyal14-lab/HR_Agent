import numpy as np


def cosine_similarity(
    vector1,
    vector2
):

    a = np.array(vector1)

    b = np.array(vector2)


    score = (
        np.dot(a, b)
        /
        (
            np.linalg.norm(a)
            *
            np.linalg.norm(b)
        )
    )


    return float(score)