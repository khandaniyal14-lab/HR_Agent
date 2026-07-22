import os


UPLOAD_DIR = "uploads"



def save_resume_file(
    application_id,
    filename,
    file_data
):

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True
    )


    file_name = (
        f"{application_id}_{filename}"
    )


    file_path = os.path.join(
        UPLOAD_DIR,
        file_name
    )


    with open(
        file_path,
        "wb"
    ) as file:

        file.write(file_data)


    return file_path



def delete_resume_file(
    file_path
):

    if os.path.exists(file_path):

        os.remove(file_path)