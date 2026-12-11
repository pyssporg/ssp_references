#ifndef GAINOFFSET_GENERATOR_H
#define GAINOFFSET_GENERATOR_H

#include "GainOffset_InterfaceCommon.h"

/* Generated interface for Generator. Do not edit manually. */

#define GAINOFFSET_GENERATOR_GUID "{7f7f9f83-5b79-5d59-8c71-aae84f8de4ac}"

typedef enum GainOffset_Generator_ValueReference {
  GAINOFFSET_GENERATOR_VR_GAIN = 0,
  GAINOFFSET_GENERATOR_VR_OFFSET = 1,
  GAINOFFSET_GENERATOR_VR_FREQUENCY = 2,
  GAINOFFSET_GENERATOR_VR_Y_VALUE = 3,
} GainOffset_Generator_ValueReference;

enum { GainOffset_Generator_VrCount = 4 };

typedef struct GainOffset_Generator_VrInfo {
  unsigned int value_reference;
  GainOffset_DataType type;
  bool writable;
} GainOffset_Generator_VrInfo;

static const GainOffset_Generator_VrInfo GainOffset_Generator_VR_INFO[] = {
  {GAINOFFSET_GENERATOR_VR_GAIN, GAINOFFSET_DATA_REAL, true},
  {GAINOFFSET_GENERATOR_VR_OFFSET, GAINOFFSET_DATA_REAL, true},
  {GAINOFFSET_GENERATOR_VR_FREQUENCY, GAINOFFSET_DATA_REAL, true},
  {GAINOFFSET_GENERATOR_VR_Y_VALUE, GAINOFFSET_DATA_REAL, false},
};
enum { GainOffset_Generator_VrInfoCount = 4 };

#ifdef __cplusplus
#include <string>

struct GainOffset_Generator_Instance {
  GainOffset_VrMapping vr_map[4] = {};
  double gain = 2.0;
  double offset = 0.5;
  double frequency = 1.0;
  GainOffset_RealSignal y = {};
  /* Implementer-owned state; the runtime never reads or writes it. */
  void* user_data = nullptr;
  void* runtime_context = nullptr;  /* Shell-owned; the runtime sets it, the model reads it. */
};

inline void GainOffset_Generator_initialize_vr_map(GainOffset_Generator_Instance* instance) {
  for (size_t i = 0; i < GainOffset_Generator_VrCount; ++i) {
    instance->vr_map[i] = {nullptr, GAINOFFSET_DATA_NONE, false};
  }
  instance->vr_map[GAINOFFSET_GENERATOR_VR_GAIN] = {&instance->gain, GAINOFFSET_DATA_REAL, true};
  instance->vr_map[GAINOFFSET_GENERATOR_VR_OFFSET] = {&instance->offset, GAINOFFSET_DATA_REAL, true};
  instance->vr_map[GAINOFFSET_GENERATOR_VR_FREQUENCY] = {&instance->frequency, GAINOFFSET_DATA_REAL, true};
  instance->vr_map[GAINOFFSET_GENERATOR_VR_Y_VALUE] = {&instance->y.value, GAINOFFSET_DATA_REAL, false};
}

#endif  /* __cplusplus */
#endif  /* GAINOFFSET_GENERATOR_H */