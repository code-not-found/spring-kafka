package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import example.avro.User;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, User> kafkaTemplate;

  private final String avroTopic;

  public Sender(KafkaTemplate<String, User> kafkaTemplate,
      @Value("${app.topic.avro}") String avroTopic) {
    this.kafkaTemplate = kafkaTemplate;
    this.avroTopic = avroTopic;
  }

  public void send(User user) {
    LOGGER.info("sending user='{}'", user);
    kafkaTemplate.send(avroTopic, user);
  }
}
