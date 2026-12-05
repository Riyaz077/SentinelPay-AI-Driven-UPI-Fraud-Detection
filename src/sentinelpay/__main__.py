from sentinelpay.generator import generate_transactions
if __name__ == "__main__":
    print(generate_transactions(10).to_string(index=False))
