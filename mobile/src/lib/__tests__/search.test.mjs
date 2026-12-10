// Teste da busca de manhwas (src/lib/search.ts). Roda em Node 22.6+ (type stripping):
//   node src/lib/__tests__/search.test.mjs
// Os títulos são reais do acervo (formato "PT - EN", só EN ou só PT).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildSearchIndex, searchIndex, normalizeText } from '../search.ts';

let passed = 0;
function test(name, fn) {
    fn();
    passed++;
    console.log(`  ok  ${name}`);
}

const TITLES = [
    'Omniscient Reader\'s Viewpoint',
    'Beginning After The End',
    'World After The End',
    'Taming Master',
    'Tower of God 1° Temporada',
    'O Demônio Celestial Destrói a Torre - The Heavenly Demon Smashes the Tower',
    'Túmulo do Cisne - Swan\'s Grave',
    'Carl, o Explorador de Masmorras - Dungeon Crawler Carl',
    'O Imperador de Aço - The Steel Emperor',
    'Eu Era o Lixo! - I Was That Trash',
    'Return of The SSS-Class Ranker',
    'Ranker\'s Return',
    'Solo Leveling: Ragnarok - A História do Filho do Menino Sung',
    'Solo Max Level Newbie',
    'O Rei Demônio de 18 Anos - The 18-Year Old Demon King',
    'Demon King Overrun',
    'Regressão Absoluta - Absolute Regression',
    'Duquesa em Ruínas - Duchess in Ruins',
    'Surviving the Game as a Barbarian - Sobrevivendo no Jogo Como um Bárbaro',
    'Assim Me Tornei a Vilã - That\'s How I Became a Villainess',
    'Second Life Ranker',
    'O Glutão - The Glutton',
    'Que tipo de Bolinho de Arroz é esse? - What Kind of Rice Cake Is This?',
    'Slave B',
];
const items = TITLES.map((title, id) => ({ id, title }));
const index = buildSearchIndex(items, m => m.title);
const search = q => searchIndex(index, q).map(m => m.title);
const first = q => search(q)[0];

test('normaliza acento, caixa e pontuação', () => {
    assert.equal(normalizeText('  Túmulo do CISNE - Swan\'s Grave!! '), 'tumulo do cisne swans grave');
});

test('consulta vazia ou só espaço → nada', () => {
    assert.deepEqual(search(''), []);
    assert.deepEqual(search('   '), []);
});

test('título exato vem primeiro', () => {
    assert.equal(first('Beginning After The End'), 'Beginning After The End');
    assert.equal(first('tower of god'), 'Tower of God 1° Temporada');
});

test('erros de digitação', () => {
    assert.equal(first('omniscent readers view point'), 'Omniscient Reader\'s Viewpoint');
    assert.equal(first('beggining after the end'), 'Beginning After The End');
    assert.equal(first('dugeon crawler'), 'Carl, o Explorador de Masmorras - Dungeon Crawler Carl');
    assert.equal(first('taming mastr'), 'Taming Master');
    assert.equal(first('the stel emperor'), 'O Imperador de Aço - The Steel Emperor');
    assert.equal(first('solo levling'), 'Solo Leveling: Ragnarok - A História do Filho do Menino Sung');
    assert.equal(first('regresion'), 'Regressão Absoluta - Absolute Regression');
});

test('sem acento acha com acento', () => {
    assert.equal(first('duquesa em ruinas'), 'Duquesa em Ruínas - Duchess in Ruins');
    assert.equal(first('imperador de aco'), 'O Imperador de Aço - The Steel Emperor');
});

test('palavras grudadas ou separadas', () => {
    assert.equal(first('sololeveling'), 'Solo Leveling: Ragnarok - A História do Filho do Menino Sung');
    assert.equal(first('omniscient reader view point'), 'Omniscient Reader\'s Viewpoint');
});

test('digitação incompleta', () => {
    assert.equal(first('omnisc'), 'Omniscient Reader\'s Viewpoint');
    assert.ok(search('tam').includes('Taming Master'));
});

test('PT acha título só em inglês (sinônimos)', () => {
    assert.equal(first('mestre domador'), 'Taming Master');
    assert.equal(first('leitor onisciente'), 'Omniscient Reader\'s Viewpoint');
    assert.equal(first('o comeco depois do fim'), 'Beginning After The End');
    assert.ok(search('rei demonio').includes('Demon King Overrun'));
});

test('EN acha a parte em inglês e artigo que falta não atrapalha', () => {
    assert.equal(first('tomb of the swan'), 'Túmulo do Cisne - Swan\'s Grave');
    assert.equal(first('return sss ranker'), 'Return of The SSS-Class Ranker');
    assert.equal(first('villainess'), 'Assim Me Tornei a Vilã - That\'s How I Became a Villainess');
});

test('tudo errado → nada', () => {
    assert.deepEqual(search('qwrtzx'), []);
    assert.deepEqual(search('asdkjh lkjh'), []);
    assert.deepEqual(search('zzzz yyyy'), []);
});

test('cauda fraca é cortada', () => {
    // "Solo Max Level Newbie" só bate pela metade ("solo"); com o título certo
    // casando inteiro, ele sai.
    assert.ok(!search('solo leveling ragnarok').includes('Solo Max Level Newbie'));
});

test('siglas', () => {
    assert.deepEqual(search('tbate'), ['Beginning After The End']);
    assert.deepEqual(search('TBATE'), ['Beginning After The End']);
    assert.deepEqual(search('t.b.a.t.e'), ['Beginning After The End']);
    assert.equal(first('bate'), 'Beginning After The End');
    assert.deepEqual(search('orv'), ['Omniscient Reader\'s Viewpoint']);
    assert.equal(first('tog'), 'Tower of God 1° Temporada');
    assert.ok(!search('tog').includes('O Glutão - The Glutton'));
    // Sigla que dois títulos têm: os dois vêm.
    assert.deepEqual(new Set(search('slr')),
        new Set(['Second Life Ranker', 'Solo Leveling: Ragnarok - A História do Filho do Menino Sung']));
});

test('sigla pela metade ou com uma letra trocada', () => {
    assert.equal(first('tbat'), 'Beginning After The End');
    assert.equal(first('tbaet'), 'Beginning After The End');
});

test('web e app usam a MESMA cópia do motor', () => {
    const here = fileURLToPath(new URL('../search.ts', import.meta.url));
    const web = fileURLToPath(new URL('../../../../frontend/lib/search.ts', import.meta.url));
    const strip = s => s.replace(/\r\n/g, '\n');
    assert.equal(strip(fs.readFileSync(web, 'utf8')), strip(fs.readFileSync(here, 'utf8')),
        'frontend/lib/search.ts divergiu de mobile/src/lib/search.ts — copie de novo');
});

console.log(`\n${passed} testes ok`);
