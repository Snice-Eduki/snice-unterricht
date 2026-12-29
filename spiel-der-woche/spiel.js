const tagMillis = 86_400_000;
const starttag = Date.UTC(2026, 11, 21) / tagMillis;
const berlin = new Intl.DateTimeFormat("de-DE", {
  timeZone: "Europe/Berlin", calendar: "gregory", year: "numeric", month: "numeric", day: "numeric"
});

export function kalendertag(zeit) {
  const teile = Object.fromEntries(berlin.formatToParts(zeit).map(({ type, value }) => [type, value]));
  return Date.UTC(+teile.year, +teile.month - 1, +teile.day) / tagMillis;
}

function kalenderwoche(zeit) {
  return Math.floor((kalendertag(zeit) - starttag) / 7);
}

export function naechsterMontag(zeit) {
  const montag = starttag + (kalenderwoche(zeit) + 1) * 7;
  const utc = montag * tagMillis;
  // Die Berliner Mitternacht liegt je nach Sommerzeit ein bis zwei Stunden vor UTC.
  let links = utc - 3 * 3_600_000;
  let rechts = utc;
  while (rechts - links > 1) {
    const mitte = Math.floor((links + rechts) / 2);
    if (kalendertag(mitte) < montag) links = mitte;
    else rechts = mitte;
  }
  return rechts;
}

export function wochenindex(woche, versatz, anzahl) {
  return ((woche + versatz) % anzahl + anzahl) % anzahl;
}

function element(tag, text, klasse) {
  const knoten = document.createElement(tag);
  if (text !== undefined) knoten.textContent = text;
  if (klasse) knoten.className = klasse;
  return knoten;
}

function taste(text, aktion) {
  const knopf = element("button", text);
  knopf.type = "button";
  knopf.addEventListener("click", aktion);
  return knopf;
}

function mischen(liste) {
  const kopie = [...liste];
  for (let n = kopie.length - 1; n > 0; n--) {
    const i = Math.floor(Math.random() * (n + 1));
    [kopie[n], kopie[i]] = [kopie[i], kopie[n]];
  }
  return kopie;
}

function anzeige(text) {
  const meldung = element("p", text, "feedback");
  meldung.setAttribute("role", "status");
  return meldung;
}

function ergebnis(spiel, titel, text, erneut) {
  const ueberschrift = element("h2", titel);
  ueberschrift.tabIndex = -1;
  spiel.replaceChildren(ueberschrift, element("p", text), taste("Nochmal", erneut));
  ueberschrift.focus();
}

function paare(spiel, satz, erneut) {
  const karten = mischen(satz.aufgaben.flatMap(({ aufgabe, loesung }, id) => [
    { id, text: aufgabe }, { id, text: String(loesung) }
  ]));
  const raster = element("div", undefined, "karten");
  const feedback = anzeige("");
  let erste = null;
  let treffer = 0;
  let versuche = 0;
  let gesperrt = false;

  function zeigen(knopf, text, name) {
    knopf.textContent = text;
    knopf.setAttribute("aria-label", name);
  }

  karten.forEach((karte, index) => {
    const nummer = index + 1;
    const verdeckt = `Karte ${nummer}, verdeckt`;
    const knopf = taste("?", () => {
      if (gesperrt || erste?.knopf === knopf) return;
      zeigen(knopf, karte.text, `Karte ${nummer}: ${karte.text}`);
      knopf.classList.add("ausgewaehlt");
      if (!erste) {
        erste = { id: karte.id, knopf, verdeckt };
        return;
      }
      const vorher = erste;
      erste = null;
      versuche++;
      if (vorher.id === karte.id) {
        for (const paar of [vorher.knopf, knopf]) {
          paar.classList.remove("ausgewaehlt");
          paar.classList.add("paar");
          paar.disabled = true;
        }
        treffer++;
        feedback.textContent = `${treffer} von ${satz.aufgaben.length} Paaren gefunden.`;
        if (treffer === satz.aufgaben.length) {
          ergebnis(spiel, "Alle Paare gefunden!", `${treffer} Paare in ${versuche} Versuchen.`, erneut);
        } else {
          raster.querySelector("button:enabled").focus();
        }
      } else {
        gesperrt = true;
        feedback.textContent = "Diese Karten gehören nicht zusammen.";
        setTimeout(() => {
          zeigen(vorher.knopf, "?", vorher.verdeckt);
          zeigen(knopf, "?", verdeckt);
          vorher.knopf.classList.remove("ausgewaehlt");
          knopf.classList.remove("ausgewaehlt");
          gesperrt = false;
        }, 850);
      }
    });
    zeigen(knopf, "?", verdeckt);
    raster.append(knopf);
  });
  spiel.replaceChildren(element("h2", satz.titel),
    element("p", "Decke zwei Karten auf. Eine Rechnung und ihr Ergebnis bilden ein Paar."),
    raster, feedback);
}

function fragen(spiel, satz, erneut) {
  const duell = satz.typ === "duell";
  const teams = ["Team Blau", "Team Grün"];
  const punkte = [0, 0];
  let index = 0;

  function runde(fokus = false) {
    const team = duell ? index % 2 : 0;
    const { aufgabe, loesung, wahr, falsch } = satz.aufgaben[index];
    const fortschritt = element("p", `Aufgabe ${index + 1} von ${satz.aufgaben.length}${duell ? " · " + teams[team] + " ist dran" : ""}`);
    const rechnung = element("p", duell ? `${aufgabe} = ?` : `${aufgabe} = ${loesung}`, "rechnung");
    rechnung.tabIndex = -1;
    const optionen = element("div", undefined, "optionen");
    const feedback = anzeige("");
    const weiter = taste("Weiter", () => {
      index++;
      if (index < satz.aufgaben.length) {
        runde(true);
      } else if (duell) {
        const sieger = punkte[0] === punkte[1] ? "Unentschieden" : `Gewonnen: ${teams[punkte[0] > punkte[1] ? 0 : 1]}`;
        ergebnis(spiel, sieger, `Team Blau ${punkte[0]} : ${punkte[1]} Team Grün`, erneut);
      } else {
        ergebnis(spiel, "Runde geschafft!", `${punkte[0]} von ${satz.aufgaben.length} Aufgaben richtig.`, erneut);
      }
    });
    weiter.hidden = true;

    const stand = element("p", undefined, "teams");
    function zwischenstand() {
      stand.textContent = `Team Blau ${punkte[0]} : ${punkte[1]} Team Grün`;
    }

    function antwort(gewaehlt) {
      const richtig = gewaehlt === (duell ? loesung : wahr);
      if (richtig) punkte[team]++;
      if (duell) zwischenstand();
      feedback.textContent = richtig ? "Richtig!" : duell ? `Richtig wäre ${loesung}.` :
        wahr ? "Die Gleichung stimmt." : "Die Gleichung stimmt nicht.";
      for (const knopf of optionen.children) knopf.disabled = true;
      weiter.hidden = false;
      weiter.textContent = index + 1 === satz.aufgaben.length ? "Ergebnis anzeigen" : "Weiter";
      weiter.focus();
    }

    if (duell) {
      for (const wert of mischen([loesung, ...falsch])) optionen.append(taste(String(wert), () => antwort(wert)));
      zwischenstand();
    } else {
      optionen.append(taste("Richtig", () => antwort(true)), taste("Falsch", () => antwort(false)));
    }
    const hinweis = duell ? "Wählt abwechselnd das richtige Ergebnis. Jede richtige Antwort bringt euer Team einen Punkt nach vorn." :
      "Entscheide, ob die Gleichung stimmt.";
    spiel.replaceChildren(element("h2", satz.titel), element("p", hinweis),
      ...(duell ? [stand] : []), fortschritt, rechnung, optionen, feedback, weiter);
    if (fokus) rechnung.focus();
  }

  runde();
}

const uhr = document.querySelector("[data-uhr]");
const spielfeld = document.querySelector("#spiel");
let woche = null;
let montag = 0;
let gespielteWoche = null;
let pool;
let aktiveRunde = false;

function starten(wocheZumSpielen, fokus = false) {
  gespielteWoche = wocheZumSpielen;
  aktiveRunde = false;
  const satz = pool.saetze[wochenindex(wocheZumSpielen, pool.versatz, pool.saetze.length)];
  spielfeld.dataset.typ = satz.typ;
  const erneut = () => starten(wocheZumSpielen, true);
  if (satz.typ === "paare") paare(spielfeld, satz, erneut);
  else fragen(spielfeld, satz, erneut);
  document.querySelector("#wechsel").hidden = wocheZumSpielen === woche;
  if (fokus) {
    const titel = spielfeld.querySelector("h2");
    titel.tabIndex = -1;
    titel.focus();
  }
}

function tick() {
  const jetzt = Date.now();
  const laufendeWoche = kalenderwoche(jetzt);
  if (laufendeWoche !== woche) {
    woche = laufendeWoche;
    montag = naechsterMontag(jetzt);
    if (pool && gespielteWoche !== woche) {
      if (aktiveRunde) document.querySelector("#wechsel").hidden = false;
      else starten(woche);
    }
  }
  const sekunden = Math.max(0, Math.ceil((montag - jetzt) / 1000));
  const tage = Math.floor(sekunden / 86400);
  const teile = [Math.floor(sekunden / 3600) % 24, Math.floor(sekunden / 60) % 60, sekunden % 60];
  const rest = teile.map(wert => String(wert).padStart(2, "0")).join(":");
  uhr.textContent = tage ? `${tage} ${tage === 1 ? "Tag" : "Tage"}, ${rest}` : rest;
  uhr.dateTime = `PT${sekunden}S`;
}

tick();
setInterval(tick, 250);
if (spielfeld) {
  spielfeld.addEventListener("click", (ereignis) => {
    if (ereignis.target.closest("button")) aktiveRunde = true;
  });
  document.querySelector("#wechsle").addEventListener("click", () => starten(woche, true));
  try {
    const antwort = await fetch(document.body.dataset.quelle);
    if (!antwort.ok) throw new Error("Wochensätze nicht verfügbar");
    pool = await antwort.json();
    starten(woche);
  } catch {
    spielfeld.replaceChildren(element("p", "Das Spiel konnte nicht geladen werden. Lade die Seite bitte neu."));
  }
}
