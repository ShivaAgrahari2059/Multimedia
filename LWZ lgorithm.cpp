#include <iostream>
#include <vector>
#include <string>
#include <unordered_map>
#include <ctime>
#include <cstdlib>

std::vector<int> lzw_compress(const std::string& uncompressed) {
    int dictSize = 256;
    std::unordered_map<std::string, int> dictionary;
    for (int i = 0; i < 256; i++)
        dictionary[std::string(1, i)] = i;

    std::string w;
    std::vector<int> result;
    for (char c : uncompressed) {
        std::string wc = w + c;
        if (dictionary.count(wc))
            w = wc;
        else {
            result.push_back(dictionary[w]);
            dictionary[wc] = dictSize++;
            w = std::string(1, c);
        }
    }

    if (!w.empty())
        result.push_back(dictionary[w]);
    return result;
}

std::string lzw_decompress(const std::vector<int>& compressed) {
    int dictSize = 256;
    std::unordered_map<int, std::string> dictionary;
    for (int i = 0; i < 256; i++)
        dictionary[i] = std::string(1, i);

    std::string w(1, compressed[0]);
    std::string result = w;
    for (size_t i = 1; i < compressed.size(); i++) {
        int k = compressed[i];
        std::string entry;
        if (dictionary.count(k))
            entry = dictionary[k];
        else if (k == dictSize)
            entry = w + w[0];
        else
            throw std::runtime_error("Bad compressed k");

        result += entry;
        dictionary[dictSize++] = w + entry[0];
        w = entry;
    }
    return result;
}

int main() {
    srand(time(0));
    int N = 1000;
    std::string sample;
    for (int i = 0; i < N; i++)
        sample += 'A' + rand() % 26;

    auto compressed = lzw_compress(sample);
    auto decompressed = lzw_decompress(compressed);

    std::cout << "Original size: " << sample.size() << "\n";
    std::cout << "Compressed size: " << compressed.size() << "\n";
    std::cout << "Decompressed size: " << decompressed.size() << "\n";
    std::cout << "Identical: " << (sample == decompressed ? "Yes" : "No") << "\n";

    return 0;
}
