package com.codenotfound.kafka.producer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Car;

@Component
public class Sender {

  private static final Logger LOGGER = LoggerFactory.getLogger(Sender.class);

  private final KafkaTemplate<String, Car> kafkaTemplate;

  private final String jsonTopic;

  public Sender(KafkaTemplate<String, Car> kafkaTemplate,
      @Value("${app.topic.json}") String jsonTopic) {
    this.kafkaTemplate = kafkaTemplate;
    this.jsonTopic = jsonTopic;
  }

  public void send(Car car) {
    LOGGER.info("sending car='{}'", car);
    kafkaTemplate.send(jsonTopic, car);
  }
}
