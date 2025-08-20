#include <vector>
#include <string>
#include <algorithm>
#include <numeric>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <limits>
#include <random>
#include <fstream>
#include "json.hpp"   // nlohmann::json (download single header)

using namespace std;
using json = nlohmann::json;

std::mt19937 rng(std::random_device{}());

class Dice {
public:
    int get_dice_roll() {
        return (rng() % 6 + 1);
    }
};

class Teleport {
private:
    int startIndex_;
    int endIndex_;
public:
    int get_start_index() { return startIndex_; }
    int get_end_index() { return endIndex_; }

    Teleport(int startIndex, int endIndex) : startIndex_(startIndex), endIndex_(endIndex) {}
};

class Player {
private:
    string playerName_;
    int moveOrder_;
public:
    Player() {}
    Player(string playerName) : playerName_(playerName) {}

    string getPlayerName() const { return playerName_; }
    int getMoveOrder() const { return moveOrder_; }

    void setPlayerName(const string &name) { playerName_ = name; }
    void setMoveOrder(int playerMoveOrderValue) { moveOrder_ = playerMoveOrderValue; }
};

class Game {
private:
    int board_size_;
    int moveCounter = 0;
    int cycleCounter = 1;
    vector<pair<Player, int>> playerMovePosition_;
    map<int, int> PlayerMovePositionToBoardPositionMap_;
    vector<Teleport> teleports_;
    Dice dice;
    bool isCompleted = false;

    // store last move for visualization
    json lastMove;

    void validateGame() {
        validateBoard();
        validateTeleports();
    }

    void validateBoard() {
        assert(board_size_ > 0);
        assert(isCompleted == false);
        assert(!playerMovePosition_.empty());
        for (size_t i = 0; i < playerMovePosition_.size(); i++) {
            assert(playerMovePosition_[i].second == (int)i);
            assert(PlayerMovePositionToBoardPositionMap_[i] == 0);
        }
    }

    void validateTeleports() {
        for (auto teleport: teleports_) {
            assert(teleport.get_start_index() > 0);
            assert(teleport.get_end_index() > 0);
            assert(teleport.get_start_index() < board_size_);
            assert(teleport.get_end_index() < board_size_);
            assert(teleport.get_start_index() != teleport.get_end_index());
        }
    }

    void randomiseInputOrder() {
        vector<int> inputOrder(playerMovePosition_.size());
        iota(inputOrder.begin(), inputOrder.end(), 0);
        std::random_device rd;
        std::mt19937 g(rd());

        std::shuffle(inputOrder.begin(), inputOrder.end(), g);

        for (size_t i = 0; i < playerMovePosition_.size(); i++) {
            playerMovePosition_[i].second = inputOrder[i];
            playerMovePosition_[i].first.setMoveOrder(inputOrder[i]);
        }

        sort(playerMovePosition_.begin(), playerMovePosition_.end(), [&](auto &player1, auto &player2) {
            return player1.second < player2.second;
        });
    }

    void incrementMoveCounter() {
        moveCounter++;
        if (moveCounter == (int)playerMovePosition_.size()) {
            cycleCounter++;
            moveCounter = 0;
        }
    }

    void updatePosition(int currentPlayerMoveOrderValue, string currentPlayerName, int diceRoll) {
        if (isCompleted) {
            throw invalid_argument("Game is already over");
        }

        int currentPlayerGamePosition = PlayerMovePositionToBoardPositionMap_[currentPlayerMoveOrderValue];
        int newPosition = currentPlayerGamePosition;

        if (currentPlayerGamePosition + diceRoll > board_size_) {
            cout << "Move failed as it would go out of bounds" << endl;
        } else if (currentPlayerGamePosition + diceRoll == board_size_) {
            isCompleted = true;
            newPosition = board_size_;
            cout << currentPlayerName << " has won the game!" << endl;
            cout << endl << "Game Ended with Player " << currentPlayerName << " winning in " << cycleCounter << " cycles" << endl;
        } else {
            newPosition = currentPlayerGamePosition + diceRoll;
            PlayerMovePositionToBoardPositionMap_[currentPlayerMoveOrderValue] = newPosition;
            cout << "Player " << currentPlayerName << " moved to " << newPosition << endl;

            for (auto teleport: teleports_) {
                if (teleport.get_start_index() == newPosition) {
                    newPosition = teleport.get_end_index();
                    PlayerMovePositionToBoardPositionMap_[currentPlayerMoveOrderValue] = newPosition;
                    if (teleport.get_start_index() < teleport.get_end_index()) {
                        cout << "Wow, " << currentPlayerName << " discovered a Ladder at "
                             << teleport.get_start_index() << " → " << teleport.get_end_index() << endl;
                    } else {
                        cout << "Oh No, " << currentPlayerName << " encountered a Snake at "
                             << teleport.get_start_index() << " → " << teleport.get_end_index() << endl;
                    }
                }
            }
        }

        // record last move
        lastMove = {
            {"player", currentPlayerName},
            {"from", currentPlayerGamePosition},
            {"to", newPosition}
        };
    }

public:
    Game(int board_size, vector<Player> players, vector<Teleport> teleports) : board_size_(board_size), teleports_(teleports) {
        for (size_t i = 0; i < players.size(); i++) {
            players[i].setMoveOrder(i);
            playerMovePosition_.push_back(make_pair(players[i], i));
            PlayerMovePositionToBoardPositionMap_[i] = 0;
        }

        validateGame();
        randomiseInputOrder();
    }

    bool getIsCompletedState() { return isCompleted; }

    void makeMove() {
        if (isCompleted) {
            throw invalid_argument("Game is already over");
        }

        Player &currentPlayer = playerMovePosition_[moveCounter].first;
        int diceRoll = dice.get_dice_roll();
        cout << endl << "Player " << currentPlayer.getPlayerName() << "'s turn" << endl;
        cout << "Dice gave " << diceRoll << endl;
        updatePosition(currentPlayer.getMoveOrder(), currentPlayer.getPlayerName(), diceRoll);
        incrementMoveCounter();
    }

    json exportBoardState() {
        json state;
        state["board_size"] = board_size_;
        state["teleports"] = json::array();
        for (auto &tp: teleports_) {
            state["teleports"].push_back({
                {"start", tp.get_start_index()},
                {"end", tp.get_end_index()}
            });
        }
        state["players"] = json::array();
        for (auto &p: playerMovePosition_) {
            state["players"].push_back({
                {"name", p.first.getPlayerName()},
                {"order", p.second},
                {"position", PlayerMovePositionToBoardPositionMap_[p.second]}
            });
        }
        if (!lastMove.empty()) {
            state["last_move"] = lastMove;
        }
        return state;
    }
};

// -----------------------------------

class GenerateRandom {
private:
    set<string> usedPlayerNames;
    set<int> usedBoardTeleportIndices;
    int boardSize;

public:
    GenerateRandom(int boardSizeBound = numeric_limits<int>::max()) : boardSize(boardSizeBound) {}

    string getRandomString(int stringLength = 6) {
        string randomString(6, 'a');
        for (int i = 0; i < 6; i++) {
            randomString[i] += rng() % 26;
        }

        if (usedPlayerNames.find(randomString) != usedPlayerNames.end())
            return getRandomString(stringLength);

        usedPlayerNames.insert(randomString);
        return randomString;
    }

    int getRandomIntWithinBounds() {
        int randomIntWithinBound = 1 + rng() % (boardSize - 1);
        if (usedBoardTeleportIndices.find(randomIntWithinBound) != usedBoardTeleportIndices.end())
            return getRandomIntWithinBounds();

        usedBoardTeleportIndices.insert(randomIntWithinBound);
        return randomIntWithinBound;
    }

    Player GenerateRandomPlayer() {
        return Player(getRandomString());
    }

    Teleport generateRandomTeleport(int isSnake = 0, bool isLadder = 0) {
        if (isSnake && isLadder) {
            throw invalid_argument("Cannot initialise a teleport with both isSnake and isLadder variables set to 1");
        }

        int start_index = getRandomIntWithinBounds();
        int end_index = getRandomIntWithinBounds();

        if ((start_index > end_index && isLadder) || (start_index < end_index && isSnake)) {
            swap(start_index, end_index);
        }

        return Teleport(start_index, end_index);
    }

    Teleport generateRandomSnake() { return generateRandomTeleport(1, 0); }
    Teleport generateRandomLadder() { return generateRandomTeleport(0, 1); }
};

// -----------------------------------

int main(){
    int board_size = 100;
    int num_players = 4;
    int num_snakes = 12;
    int num_ladders = 8;

    GenerateRandom randomCreator(board_size);

    vector<Player> playerDetails;
    for(int i=0;i<num_players;i++){
        playerDetails.push_back(randomCreator.GenerateRandomPlayer());
    }

    vector<Teleport> teleportDetails;
    for(int i=0;i<num_snakes;i++){
        teleportDetails.push_back(randomCreator.generateRandomSnake());
    }
    for(int i=0;i<num_ladders;i++){
        teleportDetails.push_back(randomCreator.generateRandomLadder());
    }

    Game gameInstance(board_size,playerDetails,teleportDetails);

    while(!gameInstance.getIsCompletedState()){
        gameInstance.makeMove();

        auto state = gameInstance.exportBoardState();
        ofstream out("board_state.json");
        out << state.dump(2);
        out.close();

        system("python3 board_visual.py board_state.json");
    }
}