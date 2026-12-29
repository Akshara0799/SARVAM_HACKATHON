// Practice content. Ids are saved with each result, so change the text freely but keep the ids.

export type Accent = {
  locale: string
  name: string
  region: string
  summary: string
  features: string[]
  phrases: string[]
}

export const accents: Accent[] = [
  {
    locale: 'en-GB', name: 'British English', region: 'United Kingdom',
    summary: 'Accents change quickly from place to place. London, Yorkshire, Scottish, Welsh and Northern Irish speech all sound different.',
    features: ['Many accents in England drop the R in words like “car” and “hard”. Scottish accents keep it.', '“Bath” and “dance” have a long A in the south of England and a short one in the north.', 'Everyday words include “lift”, “flat” and “queue”.'],
    phrases: ['Shall we take the lift up to the flat?', 'There was a long queue at the station.'],
  },
  {
    locale: 'en-US', name: 'American English', region: 'United States',
    summary: 'Southern, Midwestern, New York and Western speech are some of the many regional accents.',
    features: ['Most accents pronounce the R in “car” and “hard”.', 'The T in “water” and “city” often sounds like a quick D.', 'Everyday words include “elevator”, “apartment” and “line”.'],
    phrases: ['Can you tell me where the elevator is?', 'My apartment is close to the city center.'],
  },
  {
    locale: 'en-AU', name: 'Australian English', region: 'Australia',
    summary: 'Accents differ more by social background than by region, from broad to cultivated.',
    features: ['The R in “car” and “hard” is usually dropped.', 'The vowel in “day” can sound close to “die” to other English speakers.', 'Everyday words include “arvo” for afternoon and “thongs” for flip-flops.'],
    phrases: ['Are you coming to the beach this arvo?', 'It was a great day for a barbecue, mate.'],
  },
  {
    locale: 'en-CA', name: 'Canadian English', region: 'Canada',
    summary: 'Speech varies across provinces, and is close to American English in many ways.',
    features: ['Most accents pronounce the R in “car” and “hard”.', 'The vowel in “about” and “house” starts higher in the mouth for many speakers.', 'Everyday words include “washroom” and “toonie”, the two-dollar coin.'],
    phrases: ['Could you direct me to the washroom?', 'We talked about the house all night.'],
  },
  {
    locale: 'en-IN', name: 'Indian English', region: 'India',
    summary: 'There are many varieties, shaped by region and by the other languages people speak.',
    features: ['T and D are often made with the tongue curled further back.', 'V and W sound alike for many speakers.', 'Everyday words include “prepone” for moving something earlier, and “lakh”.'],
    phrases: ['Can we prepone the meeting to this morning?', 'Please do the needful before the weekend.'],
  },
]

/** Said in every accent, so the differences are easy to hear. */
export const comparePhrases = [
  'Could I have a glass of water after the dance class?',
  'The car is parked about an hour from the city.',
  'My brother says the weather will be better on Thursday.',
]

export type Sentence = { id: string; group: string; text: string }

export const sentences: Sentence[] = [
  { id: 'everyday-station', group: 'Everyday', text: 'Could you please help me find the nearest station?' },
  { id: 'everyday-coffee', group: 'Everyday', text: 'I would like to order a coffee and a sandwich.' },
  { id: 'everyday-weekend', group: 'Everyday', text: 'What are you planning to do this weekend?' },
  { id: 'everyday-late', group: 'Everyday', text: 'Sorry I am late, the traffic was terrible.' },
  { id: 'work-idea', group: 'Work', text: 'Let me explain the idea clearly and briefly.' },
  { id: 'work-experience', group: 'Work', text: 'I have experience working with a small team.' },
  { id: 'work-deadline', group: 'Work', text: 'We need more time to finish this project properly.' },
  { id: 'work-question', group: 'Work', text: 'That is a good question, let me check and get back to you.' },
  { id: 'sounds-th', group: 'Tricky sounds', text: 'My mother thinks the weather is rather cold.' },
  { id: 'sounds-vw', group: 'Tricky sounds', text: 'We visited a very wide valley in winter.' },
  { id: 'sounds-ssh', group: 'Tricky sounds', text: 'She should wash the small shirts and socks.' },
  { id: 'sounds-lr', group: 'Tricky sounds', text: 'The yellow lorry rolled slowly along the road.' },
]

export type ListeningExercise = {
  id: string
  title: string
  level: string
  passage: string
  questions: { question: string; options: string[]; answer: number }[]
}

export const listeningExercises: ListeningExercise[] = [
  {
    id: 'cafe', title: 'Ordering at a café', level: 'Beginner',
    passage: 'Hello, can I have a large tea with no sugar, please? I would also like a piece of chocolate cake. I will sit by the window, because I am waiting for my sister.',
    questions: [
      { question: 'What does the customer want to eat?', options: ['A sandwich', 'Chocolate cake', 'Nothing', 'Biscuits'], answer: 1 },
      { question: 'Who is the customer waiting for?', options: ['A sister', 'A friend', 'A waiter', 'A colleague'], answer: 0 },
    ],
  },
  {
    id: 'phone-message', title: 'A phone message', level: 'Beginner',
    passage: 'Hi Ravi, it is Meera. I cannot come to the cinema tonight, because I have to work late. Are you free on Saturday instead? Call me after nine. Bye!',
    questions: [
      { question: 'Why is Meera calling?', options: ['To buy tickets', 'To change a plan', 'To ask for a job', 'To invite Ravi to dinner'], answer: 1 },
      { question: 'When should Ravi call back?', options: ['Before nine', 'On Saturday', 'After nine', 'Tomorrow morning'], answer: 2 },
    ],
  },
  {
    id: 'airport', title: 'A train from the airport', level: 'Intermediate',
    passage: 'The passenger asked at the information desk whether there was a direct train to the city centre. The attendant explained that a train left every fifteen minutes, and that the ticket machine accepted cards but not cash.',
    questions: [
      { question: 'How often does the train leave?', options: ['Every five minutes', 'Every fifteen minutes', 'Every thirty minutes', 'Every hour'], answer: 1 },
      { question: 'How can the passenger pay at the machine?', options: ['By card only', 'By cash only', 'By card or cash', 'The train is free'], answer: 0 },
    ],
  },
  {
    id: 'team-update', title: 'A team update', level: 'Intermediate',
    passage: 'Thanks, everyone. The design is finished, but testing will take longer than we planned, so the launch is moving from Monday to Thursday. Priya will tell the customers today. If you find a problem, please write it down in the shared list instead of sending an email.',
    questions: [
      { question: 'Why is the launch moving?', options: ['The design is not finished', 'Customers asked for it', 'Testing needs more time', 'Priya is on leave'], answer: 2 },
      { question: 'What should people do with problems?', options: ['Email Priya', 'Add them to the shared list', 'Call the customers', 'Wait until Thursday'], answer: 1 },
    ],
  },
  {
    id: 'remote-work', title: 'Working from home', level: 'Advanced',
    passage: 'When the company first let people work from home, managers worried that less would get done. What they found was more complicated. People finished their own tasks faster, yet new employees took longer to learn the job, since they had fewer chances to overhear how others solved problems. The company now asks everyone to come in twice a week, mainly for the sake of newcomers.',
    questions: [
      { question: 'What happened to people’s own tasks?', options: ['They were finished faster', 'They were often late', 'They did not change', 'They were given to newcomers'], answer: 0 },
      { question: 'Why did new employees learn more slowly?', options: ['They had more work', 'Their managers were worried', 'They could not overhear others', 'They came in every day'], answer: 2 },
      { question: 'Who is the new rule mainly meant to help?', options: ['Managers', 'New employees', 'Customers', 'Experienced staff'], answer: 1 },
    ],
  },
]
