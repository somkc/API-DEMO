import os
import re

from jinja2 import (
    Environment,
    FileSystemLoader
)

env = Environment(
    loader=FileSystemLoader("templates")
)

template = env.get_template(
    "test_template.j2"
)

negative_template = env.get_template(
    "negative_test_template.j2"
)

OUTPUT_DIR = (
    "output/src/test/java/tests"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


def sanitize_class_name(name):

    clean_name = re.sub(
        r'[^a-zA-Z0-9]',
        '',
        name
    )

    return clean_name.capitalize()


def replace_path_params(endpoint):

    return re.sub(
        r'\{[^}]+\}',
        '1',
        endpoint
    )


def prepare_endpoint(path):

    # SWAGGER ALREADY CONTAINS /api
    return replace_path_params(path)


def generate_test(api):

    summary = api.get(
        "summary",
        "Generated"
    )

    class_name = (
        sanitize_class_name(summary)
        + "Test"
    )

    endpoint = prepare_endpoint(
        api["path"]
    )

    rendered_code = template.render(

        class_name=class_name,

        method_name=api["method"].lower(),

        http_method=api["method"].lower(),

        endpoint=endpoint
    )

    file_path = os.path.join(
        OUTPUT_DIR,
        f"{class_name}.java"
    )

    with open(file_path, "w") as file:
        file.write(rendered_code)

    return file_path


def generate_negative_tests(api):

    generated_negative_files = []

    required_fields = api.get(
        "required_fields",
        []
    )

    endpoint = prepare_endpoint(
        api["path"]
    )

    for field in required_fields:

        clean_field = sanitize_class_name(
            field
        )

        class_name = (
            f"ValidateMissing{clean_field}Test"
        )

        rendered_code = negative_template.render(

            class_name=class_name,

            field_name=clean_field,

            http_method=api["method"].lower(),

            endpoint=endpoint
        )

        file_path = os.path.join(
            OUTPUT_DIR,
            f"{class_name}.java"
        )

        with open(file_path, "w") as file:
            file.write(rendered_code)

        generated_negative_files.append(
            file_path
        )

    return generated_negative_files