#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p Saved
src=Source/ThreeKingdomNewDawn
for suite in BattleTests TeamTests ChapterTests InnTests; do
    "${CXX:-clang++}" -std=c++20 -Wall -Wextra -Werror -pedantic -I"$src" "$src/Battle.cpp" "$src/Campaign.cpp" "Tests/$suite.cpp" -o "Saved/$suite"
    "Saved/$suite"
done
