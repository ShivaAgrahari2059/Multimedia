import random
import string

def lzw_compress(uncompressed):
    # Build the dictionary
    dict_size = 256
    dictionary = {chr(i): i for i in range(dict_size)}

    w = ""
    compressed = []
    for c in uncompressed:
        wc = w + c
        if wc in dictionary:
            w = wc
        else:
            compressed.append(dictionary[w])
            dictionary[wc] = dict_size
            dict_size += 1
            w = c

    if w:
        compressed.append(dictionary[w])
    return compressed


def lzw_decompress(compressed):
    dict_size = 256
    dictionary = {i: chr(i) for i in range(dict_size)}

    w = chr(compressed.pop(0))
    result = w
    for k in compressed:
        if k in dictionary:
            entry = dictionary[k]
        elif k == dict_size:
            entry = w + w[0]
        else:
            raise ValueError("Bad compressed k: %s" % k)
        result += entry

        # Add new entry to dictionary
        dictionary[dict_size] = w + entry[0]
        dict_size += 1

        w = entry
    return result


# Example usage
N = 1000
sample = ''.join(random.choice(string.ascii_uppercase) for _ in range(N))

compressed = lzw_compress(sample)
decompressed = lzw_decompress(compressed)

print("Original size:", len(sample))
print("Compressed size:", len(compressed))
print("Decompressed size:", len(decompressed))
print("Identical:", sample == decompressed)
