import { decisions, hash } from './review-file';

type Item = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };

type Batch = { exportHash: string; decisionHash: string };

// Each decision position belongs to exactly one category and ordered export.
function createReview<C extends string>(category: C, label: string, batches: Batch[]) {
  function name(batch: number) {
    return 'category-' + category.toLowerCase() + (batch === 1 ? '' : '-' + batch);
  }

  function batchInfo(batch: number) {
    const info = batches[batch - 1];
    if (!info) throw new Error('No decisions for this ' + label + ' batch.');
    return info;
  }

  function getDecisions(batch = 1) {
    return decisions(name(batch) + '.tsv', 250, batchInfo(batch).decisionHash);
  }

  function reviewed(text: string, batch = 1) {
    const info = batchInfo(batch);
    const report = JSON.parse(text.replace(/^\uFEFF/, ''));
    const rows: Item[] = report?.rows;
    if (report?.category !== category || !Array.isArray(rows) || rows.length !== 250 ||
        hash(JSON.stringify([report.category, rows])) !== info.exportHash)
      throw new Error('Expected the original 250 questions in ' + name(batch) + '.json.');
    const checked = getDecisions(batch);
    return rows.map((row, i) => ({ ...row, ...checked[i] }));
  }

  function previousIds(read: (file: string) => string) {
    const ids = new Set<number>();
    for (let batch = 1; batch <= batches.length; batch++) {
      const text = read('out/factcheck/' + name(batch) + '.json');
      for (const row of reviewed(text, batch)) ids.add(row.id);
    }
    return ids;
  }

  return { category, label, count: batches.length, name, getDecisions, reviewed, previousIds };
}

const mythology = createReview('MYTHOLOGY', 'Mythology', [
  {
    exportHash: '806fe508839778f45f04a4a5ef3f419222992d2abcad6a0a93749810d9e8a200',
    decisionHash: '5e641026958f5411228376f89d6672823dcec17955fba261ad7291095dfdb07a',
  },
  {
    exportHash: 'a59e50a9596da062dec537e93dfb257719c2a1c16d1ffff05ec43ce235d23a9a',
    decisionHash: 'ef63f8f04ae736c91efed754bbe32ea10d8506e71af67c51455413c03449256c',
  },
  {
    exportHash: 'aa1e80b7a7453e0667feb69cf84d376f1b142b7e210e53a334931b6ec5a244ec',
    decisionHash: '2322ef10209ffd787eed48d1444d5ab70d2b9850c7b5f69b1ff474df6579e4a8',
  },
  {
    exportHash: '0a112613d11df45b17cd7fbb8a8bdcb1e9366771720c750b9e59b37e7ba6813c',
    decisionHash: '19bf3d92109c04796c476a8b36b90be94166a2950bdebeb529aba8e613a1a9c8',
  },
]);

const hobbies = createReview('HOBBIES_PASTIMES', 'Hobbies & Pastimes', [
  {
    exportHash: '0250dd0c1ef6851480c7a1c11bb7e832a3316666fb5d3a14da538b26b3302bf0',
    decisionHash: '41f846e0c67f855792109e3465d249bde7cb8a30abac556a5d9b91733cc4d507',
  },
  {
    exportHash: '15c93efbe751cce4cc32a4621008913e8a5f5ab1767072b8b636f925ce481075',
    decisionHash: '3f0ccd6f1156ab045a6627fd2d485ad096b59cb461c42da63cc05904e3b297f6',
  },
  {
    exportHash: 'c4e845a582ddf6f14bc0aff6a65651497bd5c7ecc061e12ebf6e211a16ce2970',
    decisionHash: '2e089ad03d0e9a1980136b5cfe4acba152b40aae5dd4a1d805bba48e9d883d96',
  },
  {
    exportHash: 'f021439fdba8d52444521c108c291f7920420b703f4b8c7ca77e1117051aede2',
    decisionHash: '48d43bd1d28acbb10cb0edad995a6fe28cfc3293de34ac708f439477939ba6c7',
  },
]);

const technology = createReview('TECHNOLOGY', 'Technology', [
  {
    exportHash: '888095fccd91530d94cc3cfa72a067e8a5f53a4bf29af92e5f066d7b88f3ac75',
    decisionHash: '22cdb7e071c166feb2e2a3495b1d5a396107ef15bc70bd203ac143500e61fe03',
  },
  {
    exportHash: '47d0d797e3ecc5fa7c6f2431a3f87fa6346dce2504f8494df71db200c9b1bbfe',
    decisionHash: '3a1ee65ed0eba69a868a55daeb9daa58d28ba50fdacd0063f2c64961087919f0',
  },
  {
    exportHash: '6f6342ddf68b53d42019b87c9971698d5f96b06c1ef0d38ceeee02f3c1fd0d9b',
    decisionHash: '7d762d7e0eab67213252822155ffdfc1c2d70643058bbd39e6c64a6160197525',
  },
  {
    exportHash: '45d447aea26830ccfa493e6eb83b2d8e3297925f9709881cca41a530545712bf',
    decisionHash: 'b0b3a75e0b85b35f9079492f6fa5970c89c2e990bf13dc9a33e2a16273f92151',
  },
  {
    exportHash: 'ee9161ec4cfc80a88b973e9153796138fc3a84767dc6244597660fdf04205e4e',
    decisionHash: '66ad20878742c52d9157b4cdf41f136b1d57241341510ff4290a9c5eacb0dda8',
  },
  {
    exportHash: '98cc41ab9c316dc49553e77e0dca0ee9f3f5545e405138e0ffdb400f6923e28b',
    decisionHash: '72d878a0c28a61b3fec3f8c13775603ef4d55714554687f617622e4655892468',
  },
]);

const generalKnowledge = createReview('GENERAL_KNOWLEDGE', 'General Knowledge', [
  {
    exportHash: 'e75ecec5de2d2c56a7bec1c6cad8eb8198fe983a38e245fb349a59c406fdffff',
    decisionHash: '01cfc7ed1dc72eb4af6ff2507a9b5517ca0bce3d090c176e306af36b6bca1a2f',
  },
  {
    exportHash: '7414c8c377fa448a0c00ff9974a4977a57cd9eb4b76211b55b2a25932b9d4e02',
    decisionHash: '8a5ca6ca98852c1750c37211a8291945dd4ae03a6d971b333d0f4d113b606165',
  },
  {
    exportHash: 'cf34f603e910033987e03f4244d1e25b42776af9eca618639810fd6546cb8ba2',
    decisionHash: '7a01d0cb58617d27ce6ccb445fd4ac4019b5ed44a9a000ef26a1ebb4d91c6c8a',
  },
  {
    exportHash: '661f52fd7b6beb3ff88b9be66c75414bf705da64e4e78dd0e3534a362970930a',
    decisionHash: '634ef826f396ee8ac83aca69c2291d4c6f50a54bf35744994cc9e7dfbfe353cb',
  },
  {
    exportHash: '580c3fd2a1b104a5a6d6608abb0d4d095ce53bdcf873b4243bbf61aba9327f24',
    decisionHash: 'f70540b8e0c1e1d3bea4d6b2f0c6d8d7ebc3776fcdb1d60e15533df3cfd1d665',
  },
  {
    exportHash: 'b495a1e37018f6f8af12f4602367f2945758500fcd45166f4ff029550a906bc2',
    decisionHash: '42885a9b21c64b38d8ca8d969e1e321512ac8a158e22e96ca3d0c3718ecfd068',
  },
]);

const history = createReview('HISTORY', 'History', [
  {
    exportHash: 'ded3154e562843c3ee4eea0788985805d1b45c23753f6be1b5e8cdfbe8878b7a',
    decisionHash: '9caeab2e4122b3af4a78cb66b3d74e4b22f81f6c6bf9beb841df07f376a6b605',
  },
  {
    exportHash: 'a7cb5654391287ae84b57dd53f70c52bbec0b56b09e81689c8a96ac0104a017b',
    decisionHash: 'e3c8343a409febfb9bfddd9ce8afb2a1399f6ff8c2d3f3f60e300f13826863e6',
  },
  {
    exportHash: 'aa839526956484e53cf506c50cd6488622693da86aec86583c89143f4d225c22',
    decisionHash: 'dbf61ff1056d226c6df4a5e0b1699ba1432df9b90cac2ed48631633ef929674e',
  },
  {
    exportHash: 'd5d2b3154c249ec6c5d5ba991c47713f95e87ead943240db7f6c6a0da8dbb30a',
    decisionHash: 'a0145a43235e6238e147c7984012793832c51821c69ad33898b1231e3f59286f',
  },
  {
    exportHash: 'e6c7b7f004a488fad34c30876e584a03ac75788f7639c51a564b1a54065f21cc',
    decisionHash: '532d39b64d96fed21f02eb9e94682bcd92501ed90f95a237913c87a7fa82d906',
  },
  {
    exportHash: 'a1a18ac51226a02b2f3bd1ce53e303e55c28367ba5191aba9be620b55f92499c',
    decisionHash: '7c52a1e827770145744dc7a37e70a9680891931972dcca1847d9ed4300ddc3e5',
  },
  {
    exportHash: '53b9af1db4b451d7a4107cd11b1474c3228daa682840654cf72694b06627a1ad',
    decisionHash: '96d28532cf9feff8ee2f10d82c9139e308b87d0bc138985d178aa6f1c3aa1910',
  },
]);

const reviews = [mythology, hobbies, technology, generalKnowledge, history];
export const reviewedCategories = reviews.map(review => review.category);
export type ReviewedCategory = typeof reviewedCategories[number];

export function reviewFor(category: string) {
  return reviews.find(review => review.category === category);
}

export const {
  name: mythologyName, count: reviewedMythologyCount, getDecisions: mythologyDecisions,
  reviewed: reviewedMythology, previousIds: reviewedMythologyIds,
} = mythology;
