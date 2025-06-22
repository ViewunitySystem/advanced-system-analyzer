
import os
import logging
from bs4 import BeautifulSoup
from typing import Set, List

directory = "./"
keep_files = {"index.html"}

def finde_verlinkte_dateien() -> Set[str]:
    verlinkte = set()
    for filename in os.listdir(directory):
        if filename.endswith(".html"):
            filepath = os.path.join(directory, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as file:
                    soup = BeautifulSoup(file, "html.parser")
                    for link in soup.find_all("a", href=True):
                        href = link["href"].split("?")[0].split("#")[0]
                        if not href.startswith(("http://", "https://", "#")):
                            verlinkte.add(os.path.basename(href))
            except Exception as e:
                logging.error(f"Fehler beim Verarbeiten von {filepath}: {e}")
    return verlinkte

def finde_zu_loeschende_dateien(alle_links: Set[str]) -> List[str]:
    loeschkandidaten = []
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if (
            os.path.isfile(filepath)
            and filename.endswith(".html")
            and filename not in alle_links
            and filename not in keep_files
        ):
            loeschkandidaten.append(filepath)
    return loeschkandidaten

def ausfuehren(dateien: List[str]) -> str:
    if not dateien:
        return "🚮 Keine Dateien zum Löschen gefunden."
    result = "\n🚮 Lösche folgende Dateien:\n"
    for f in dateien:
        try:
            os.remove(f)
            result += f"✅ Gelöscht: {f}\n"
        except Exception as e:
            result += f"❌ Fehler bei {f}: {e}\n"
    return result
