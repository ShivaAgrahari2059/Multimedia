import os
import struct
from pathlib import Path

# ---------------- LZW COMPRESSION LOGIC ---------------- #

def lzw_compress(data: bytes):
    """Compresses bytes into a list of 16-bit integers."""
    dictionary = {bytes([i]): i for i in range(256)}
    current = b""
    compressed = []
    code = 256

    for byte in data:
        temp = current + bytes([byte])
        if temp in dictionary:
            current = temp
        else:
            compressed.append(dictionary[current])
            if code < 65536:
                dictionary[temp] = code
                code += 1
            current = bytes([byte])

    if current:
        compressed.append(dictionary[current])
    return compressed


def lzw_decompress(compressed_codes):
    """Reconstructs original bytes from 16-bit integers."""
    if not compressed_codes:
        return b""

    dictionary = {i: bytes([i]) for i in range(256)}
    next_code = 256

    current_entry = dictionary[compressed_codes[0]]
    result = [current_entry]

    for code in compressed_codes[1:]:
        if code in dictionary:
            entry = dictionary[code]
        elif code == next_code:
            entry = current_entry + current_entry[:1]
        else:
            raise ValueError("Data corruption detected.")

        result.append(entry)
        
        if next_code < 65536:
            dictionary[next_code] = current_entry + entry[:1]
            next_code += 1
        current_entry = entry

    return b"".join(result)


# ---------------- MAIN PROCESSOR ---------------- #

def main():
    # Folder Setup
    input_dir = Path("input")
    output_dir = Path("output")
    recovered_dir = Path("recovered")

    for d in [input_dir, output_dir, recovered_dir]:
        d.mkdir(exist_ok=True)

    # Table Header Definition
    # Columns: Name, Orig, Comp, Ratio, %, Status
    header = f"{'File Name':<20} | {'Orig (B)':<10} | {'Comp (B)':<10} | {'Ratio':<8} | {'Savings %':<10} | {'Status'}"
    print(f"\n{header}")
    print("-" * len(header))

    for file_path in input_dir.glob("*"):
        if not file_path.is_file():
            continue

        try:
            # 1. Read
            original_data = file_path.read_bytes()
            if not original_data: continue

            # 2. Compress & Save Binary
            compressed_codes = lzw_compress(original_data)
            out_filename = f"com_{file_path.name}"
            out_path = output_dir / out_filename
            
            with open(out_path, "wb") as f:
                f.write(struct.pack(f">{len(compressed_codes)}H", *compressed_codes))

            # 3. Decompress & Validate
            with open(out_path, "rb") as f:
                raw_bin = f.read()
                count = len(raw_bin) // 2
                packed_codes = list(struct.unpack(f">{count}H", raw_bin))

            recovered_data = lzw_decompress(packed_codes)
            
            # Save Recovered
            (recovered_dir / file_path.name).write_bytes(recovered_data)

            # 4. Metrics Calculation
            orig_size = file_path.stat().st_size
            comp_size = out_path.stat().st_size
            
            ratio = orig_size / comp_size if comp_size > 0 else 0
            # Calculation for percentage: ((Original - Compressed) / Original) * 100
            savings_pct = ((orig_size - comp_size) / orig_size) * 100 if orig_size > 0 else 0
            status = "Success" if original_data == recovered_data else "Failed"

            # 5. Print Table Row
            print(f"{file_path.name[:20]:<20} | {orig_size:<10} | {comp_size:<10} | {ratio:>7.2f}x | {savings_pct:>8.1f}% | {status}")

        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")

    print("-" * len(header))

if __name__ == "__main__":
    main()