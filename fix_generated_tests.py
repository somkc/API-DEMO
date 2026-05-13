import os

TEST_FOLDER = "src/test/java/tests"

for file_name in os.listdir(TEST_FOLDER):

    if file_name.endswith(".java"):

        file_path = os.path.join(
            TEST_FOLDER,
            file_name
        )

        with open(file_path, "r") as file:
            content = file.read()

        # REMOVE JAVA TEXT BLOCKS
        if '"""' in content:

            start = content.find('String payload = """')

            end = content.find('""";', start)

            if start != -1 and end != -1:

                replacement = (
                    'String payload = "{ }";'
                )

                content = (
                    content[:start]
                    + replacement
                    + content[end + 4:]
                )

        # UPDATE BASE URI
        content = content.replace(
            'http://127.0.0.1:8000',
            'http://localhost:9966/petclinic'
        )

        with open(file_path, "w") as file:
            file.write(content)

print("Generated tests fixed successfully.")