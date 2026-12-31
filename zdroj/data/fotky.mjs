// jen fotky s volnou licencí, autor a licence ověřené na Wikimedia Commons
const smith = { s: 'multipress', a: 'Wikideas1', l: 'CC0', u: 'https://commons.wikimedia.org/wiki/File:Smith_machine.webp', p: 'Multipress od značky Matrix, ten ve tvé posilovně může vypadat trochu jinak.' };
const press = { s: 'legpress-45', a: 'Paulmcdonald', l: 'CC BY-SA 4.0, zmenšeno', u: 'https://commons.wikimedia.org/wiki/File:Leg_Press_Machine.jpg', p: 'Šikmý leg press s naloženými kotouči, pohled zepředu.' };
const ext = { s: 'legext', a: 'GeorgeStepanek (autor podle Wikimedia Commons)', l: 'CC BY-SA 3.0, převedeno do WebP', u: 'https://commons.wikimedia.org/wiki/File:LegExtensionMachineExercise.JPG', p: 'Stroj na předkopávání, začátek a konec pohybu.' };
export const FOTKY = {
  'bench-multi': smith, 'bench-sikma-multi': smith, 'ohp-multi': smith, 'row-multi': smith, 'drep-multi': smith, 'split-multi': smith, 'rdl-multi': smith, 'thrust-multi': smith, 'vypony-multi': smith,
  'legpress-45': press, 'legpress-vysoko': press, 'legpress-siroko': press, legext: ext, 'legext-jedna': ext,
};
