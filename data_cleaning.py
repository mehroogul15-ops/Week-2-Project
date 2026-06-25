import json
import os

def clean_and_validate_dataset(input_path, cleaned_path, train_path, test_path, split_ratio=0.8):
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return

    total_records = 0
    clean_records = []
    seen_instructions = set()
    empty_fields = 0
    duplicates = 0

    print("Starting dataset validation and process tracking...")
    
    with open(input_path, 'r', encoding='utf-8') as infile:
        for line in infile:
            if not line.strip():
                continue
            total_records += 1
            
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping line {total_records}: Invalid JSON format structure.")
                continue

            # Standardize structural mapping across formats
            instruction = data.get("instruction", "").strip()
            # Handle Week 1 'response' vs Week 2 'output' key variations seamlessly
            output = data.get("output", data.get("response", "")).strip()

            if not instruction or not output:
                empty_fields += 1
                continue

            if instruction.lower() in seen_instructions:
                duplicates += 1
                continue

            seen_instructions.add(instruction.lower())
            
            # Construct verified, standardized format layout
            clean_records.append({
                "instruction": instruction,
                "input": "",
                "output": output
            })

    # Save complete unified master dataset
    with open(cleaned_path, 'w', encoding='utf-8') as outfile:
        for record in clean_records:
            outfile.write(json.dumps(record, ensure_ascii=False) + '\n')

    # Generate Train/Test mathematical split sets
    split_index = int(len(clean_records) * split_ratio)
    train_set = clean_records[:split_index]
    test_set = clean_records[split_index:]

    with open(train_path, 'w', encoding='utf-8') as train_file:
        for record in train_set:
            train_file.write(json.dumps(record, ensure_ascii=False) + '\n')

    with open(test_path, 'w', encoding='utf-8') as test_file:
        for record in test_set:
            test_file.write(json.dumps(record, ensure_ascii=False) + '\n')

    print("\n====== Pipeline Automation Execution Metrics ======")
    print(f"Total Raw Inputs Processed : {total_records}")
    print(f"Empty Fields Filtered      : {empty_fields}")
    print(f"Duplicates Stripped        : {duplicates}")
    print(f"Verified Clean Output Logs : {len(clean_records)}")
    print(f"Training Set Distribution  : {len(train_set)}")
    print(f"Testing Set Distribution   : {len(test_set)}")
    print("====================================================\n")

if __name__ == "__main__":
    clean_and_validate_dataset(
        input_path="cleaned_examples.jsonl", # Week 1 file as original input source
        cleaned_path="cleaned_examples_v2.jsonl",
        train_path="train_v2.jsonl",
        test_path="test_v2.jsonl"
    )