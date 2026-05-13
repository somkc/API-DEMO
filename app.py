from generator.code_generator import (
    generate_test,
    generate_negative_tests
)

from fastapi import (
    FastAPI,
    UploadFile,
    File
)

import shutil
import os
import json

app = FastAPI()

UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


@app.get("/")
def home():

    return {
        "message": "Spec2Test AI Running"
    }


@app.post("/upload-swagger")
async def upload_swagger(
    file: UploadFile = File(...)
):

    file_location = (
        f"{UPLOAD_DIR}/{file.filename}"
    )

    with open(
        file_location,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    with open(
        file_location,
        "r"
    ) as f:

        swagger_data = json.load(f)

    extracted_apis = []

    paths = swagger_data.get(
        "paths",
        {}
    )

    for path, methods in paths.items():

        for method, details in methods.items():

            required_fields = []

            request_body = details.get(
                "requestBody",
                {}
            )

            content = request_body.get(
                "content",
                {}
            )

            json_schema = (
                content.get(
                    "application/json",
                    {}
                )
                .get(
                    "schema",
                    {}
                )
            )

            required_fields = json_schema.get(
                "required",
                []
            )

            extracted_apis.append({

                "method": method.upper(),

                "path": path,

                "summary": details.get(
                    "summary",
                    "Generated"
                ),

                "required_fields": required_fields
            })

    generated_files = []

    negative_files = []

    for api in extracted_apis:

        generated_file = generate_test(api)

        generated_files.append(
            generated_file
        )

        negative_tests = (
            generate_negative_tests(api)
        )

        negative_files.extend(
            negative_tests
        )

    shutil.make_archive(
        "generated-framework",
        "zip",
        "output"
    )

    return {

        "message":
            "Swagger uploaded successfully",

        "total_apis":
            len(extracted_apis),

        "happy_path_tests":
            len(generated_files),

        "negative_tests_generated":
            len(negative_files),

        "total_generated_files":
            len(generated_files)
            + len(negative_files),

        "generated_files":
            generated_files + negative_files,

        "zip_file":
            "generated-framework.zip"
    }