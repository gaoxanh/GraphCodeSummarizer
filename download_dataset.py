from datasets import load_dataset

dataset = load_dataset(
    "claudios/code_search_net",
    "python"
)

dataset.save_to_disk("./data/raw/codesearchnet_python")

print(dataset)