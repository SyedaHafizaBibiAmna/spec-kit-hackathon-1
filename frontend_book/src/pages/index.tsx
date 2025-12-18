import type {ReactNode} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';
import Heading from '@theme/Heading';

import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <div className="row">
          <div className="col col--7">
            <div className={styles.heroContent}>
              <Heading as="h1" className={clsx('hero__title', styles.heroTitle)}>
                {siteConfig.title}
              </Heading>
              <p className={clsx('hero__subtitle', styles.heroSubtitle)}>
                {siteConfig.tagline}
              </p>
              <div className={styles.buttons}>
                <Link
                  className="button button--primary button--lg"
                  to="/docs/intro">
                  Get Started with ROS 2 - 5min ⏱️
                </Link>
                <Link
                  className="button button--secondary button--lg"
                  to="/docs/module-1/chapter-1-ros2-fundamentals">
                  Explore Modules
                </Link>
              </div>
            </div>
          </div>
          <div className={clsx('col col--5', styles.heroImageContainer)}>
            <div className={styles.heroImage}>
              <img
                src={require('@site/static/img/docusaurus-social-card.jpg').default}
                alt="ROS 2 Education Hero"
                className={styles.heroImg}
              />
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}

export default function Home(): ReactNode {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Welcome to ${siteConfig.title}`}
      description="Learn ROS 2 for Humanoid Robotics - Comprehensive educational platform">
      <HomepageHeader />
      <main>
        <HomepageFeatures />
      </main>
    </Layout>
  );
}