import React from 'react';
import clsx from 'clsx';
import styles from './HomepageFeatures.module.css';

const FeatureList = [
  {
    title: 'Easy Integration',
    Svg: require('../../static/img/undraw_docusaurus_mountain.svg').default,
    description: (
      <>
        RAG Chatbot seamlessly integrates with your Docusaurus documentation site,
        providing AI-powered search and conversation capabilities.
      </>
    ),
  },
  {
    title: 'Context Aware',
    Svg: require('../../static/img/undraw_docusaurus_tree.svg').default,
    description: (
      <>
        The chatbot understands the current page context and provides
        relevant answers based on the documentation content.
      </>
    ),
  },
  {
    title: 'Powered by AI',
    Svg: require('../../static/img/undraw_docusaurus_react.svg').default,
    description: (
      <>
        Built with modern AI technologies to provide accurate,
        contextually relevant responses to user queries.
      </>
    ),
  },
];

function Feature({Svg, title, description}) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center">
        <Svg className={styles.featureSvg} alt={title} />
      </div>
      <div className="text--center padding-horiz--md">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}