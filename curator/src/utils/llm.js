import { ChatOpenAI } from "@langchain/openai";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";

const apiKey = process.env.REACT_APP_OPENAI_API_KEY;
const llm = new ChatOpenAI({
  modelName: "gpt-4.1",
  apiKey: apiKey,
});

export const callLlm = async (prompt, uuid) => {
  console.log(prompt, uuid);
  const messages = [
    new SystemMessage(
      "You are a research assistant tool. Find online resources relevant to the user's requests. "
    ),
    new HumanMessage(prompt),
  ];
  const { content } = await llm.invoke(messages, {
    configurable: { thread_id: uuid },
  });
  // const {content} = await llm.invoke(messages)
  return content;
};