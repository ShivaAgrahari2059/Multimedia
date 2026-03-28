import os
import struct
from pathlib import Path

# ---------------- LZW COMPRESSION (BINARY OPTIMIZED) ---------------- #

def lzw_compress(data: bytes):
    """
    Compresses bytes into a list of 16-bit integers.
    Uses a 65536 limit to fit into 'Unsigned Short' binary format.
    """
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
            # Keep dictionary within 16-bit bounds (0-65535)
            if code < 65536:
                dictionary[temp] = code
                code += 1
            current = bytes([byte])

    if current:
        compressed.append(dictionary[current])
    return compressed


# ---------------- LZW DECOMPRESSION ---------------- #

def lzw_decompress(compressed_codes):
    """
    Reconstructs the original bytes from 16-bit integer codes.
    """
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
            raise ValueError("Data corruption detected: Invalid LZW code.")

        result.append(entry)
        
        if next_code < 65536:
            dictionary[next_code] = current_entry + entry[:1]
            next_code += 1
        current_entry = entry

    return b"".join(result)


# ---------------- MAIN PROCESSOR ---------------- #

def main():
    # Folder Configuration
    base_path = Path(".")
    input_dir = base_path / "input"
    output_dir = base_path / "output"
    recovered_dir = base_path / "recovered"

    # Create directories if they don't exist
    for folder in [output_dir, recovered_dir]:
        folder.mkdir(exist_ok=True)

    print(f"\n{'[ PROCESSING LZW COMPRESSION ]':^70}\n")
    print(f"{'Original File':<25} | {'Compressed File':<25} | {'Size Δ':<10} | {'Status'}")
    print("-" * 75)

    # Process every file in the input folder
    for file_path in input_dir.glob("*"):
        if not file_path.is_file():
            continue

        try:
            # 1. READ ORIGINAL
            original_data = file_path.read_bytes()
            if not original_data:
                continue

            # 2. COMPRESS
            compressed_codes = lzw_compress(original_data)

            # 3. SAVE COMPRESSED (Binary Write)
            # We use Big-Endian ('>') and Unsigned Short ('H') for 2-byte integers
            compressed_filename = f"com_{file_path.name}"
            out_path = output_dir / compressed_filename
            
            with open(out_path, "wb") as f:
                # pack takes the list of integers and turns them into raw bytes
                f.write(struct.pack(f">{len(compressed_codes)}H", *compressed_codes))

            # 4. DECOMPRESS (For verification and recovery)
            with open(out_path, "rb") as f:
                raw_bin = f.read()
                # Determine how many 2-byte integers are in the file
                count = len(raw_bin) // 2
                packed_codes = list(struct.unpack(f">{count}H", raw_bin))

            recovered_data = lzw_decompress(packed_codes)

            # 5. SAVE RECOVERED
            rec_path = recovered_dir / file_path.name
            rec_path.write_bytes(recovered_data)

            # 6. CALCULATE METRICS
            orig_size = file_path.stat().st_size
            comp_size = out_path.stat().st_size
            
            # Calculate savings percentage
            savings = ((orig_size - comp_size) / orig_size) * 100 if orig_size > 0 else 0
            is_valid = "OK" if original_data == recovered_data else "ERROR"

            print(f"{file_path.name[:25]:<25} | {compressed_filename[:25]:<25} | {savings:>7.1f}% | {is_valid}")

        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")

    print("-" * 75)
    print("\nProcess complete. Check the 'output' and 'recovered' folders.\n")

if __name__ == "__main__":
    # Ensure the input directory exists for the user
    Path("input").mkdir(exist_ok=True)
    main()