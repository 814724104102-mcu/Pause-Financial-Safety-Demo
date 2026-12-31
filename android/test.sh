#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
java -m jdk.compiler/com.sun.tools.javac.Main -d "$tmp" app/src/main/java/org/pause/safety/Rules.java app/src/main/java/org/pause/safety/MonitorSession.java test/*.java
java -ea -cp "$tmp" org.pause.safety.RulesTest
java -ea -cp "$tmp" org.pause.safety.SessionTest
