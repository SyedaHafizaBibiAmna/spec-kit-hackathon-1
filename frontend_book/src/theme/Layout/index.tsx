import React from 'react';
import {useLocation} from '@docusaurus/router';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme-original/Layout';
import RAGChatbot from '@site/src/components/RAGChatbot/RAGChatbot';
import type {Props} from '@theme/Layout';

export default function LayoutWrapper(props: Props): JSX.Element {
  const location = useLocation();
  const {siteConfig} = useDocusaurusContext();

  // Define paths where the chatbot should appear
  // For example, hide on static pages like 404, but show on docs pages
  const showChatbot = !location.pathname.includes('404');

  return (
    <>
      <Layout {...props} />
      {showChatbot && <RAGChatbot />}
    </>
  );
}