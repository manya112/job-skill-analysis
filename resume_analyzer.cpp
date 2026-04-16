#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <set>
#include <algorithm>
using namespace std;

// Convert to lowercase
string toLower(string s) {
    transform(s.begin(), s.end(), s.begin(), ::tolower);
    return s;
}

// Remove punctuation
string cleanWord(string word) {
    string cleaned = "";
    for (char c : word) {
        if (isalnum(c) || c == '+')
            cleaned += c;
    }
    return cleaned;
}

int main(int argc, char* argv[]) {

    // Check file input
    if (argc < 2) {
        cout << "Error: No file provided" << endl;
        return 1;
    }

    ifstream file(argv[1]);
    if (!file) {
        cout << "Error: Cannot open file" << endl;
        return 1;
    }

    string word;

    // Use set for fast lookup
    set<string> keywords = {"c++", "python", "java", "react", "node", "sql"};
    set<string> found;  // auto handles duplicates

    int score = 0;

    while (file >> word) {
        word = cleanWord(word);
        word = toLower(word);

        if (keywords.find(word) != keywords.end()) {
            found.insert(word);
        }
    }

    // Score = unique skills * 10
    score = found.size() * 10;

    // OUTPUT (KEEP SAME FORMAT)
    cout << "Score:" << score << endl;

    cout << "Skills:";
    for (auto u : found) {
        cout << u << ",";
    }
    cout << endl;

    return 0;
}